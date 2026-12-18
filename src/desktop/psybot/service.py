"""Trusted business rules; authorization and record mutations share the store lock."""
from dataclasses import dataclass
from datetime import date
from urllib.parse import urlsplit
from uuid import uuid4

from .sheets import HEADERS, timestamp

ROLES = {"disabled": 0, "viewer": 1, "member": 2, "coordinator": 3, "admin": 4}
PRIORITIES = ("low", "normal", "high", "urgent")
TASK_STATES = ("open", "in_progress", "done", "cancelled", "archived")
PROJECT_STATES = ("active", "completed", "archived")
EDITABLE = {
    "Tasks": {"title", "description", "project_id", "assignee_id", "priority",
              "status", "deadline"},
    "Projects": {"title", "description", "coordinator_id", "status"},
    "Resources": {"title", "type", "url"},
    "Meetings": {"date", "participants", "agenda"},
    "Decisions": {"project_id", "text"},
    "Notes": {"project_id", "text"},
    "Archive": set(),
    "Members": {"role"},
}
REQUIRED = {"Tasks": ("title",), "Projects": ("title",), "Members": ("discord_id", "role"),
            "Resources": ("title", "type", "url"), "Meetings": ("date", "agenda"),
            "Decisions": ("text",), "Notes": ("text",), "Archive": ("text",)}
CREATE_LEVEL = {"Tasks": 2, "Projects": 3, "Members": 4, "Resources": 2,
                "Meetings": 3, "Decisions": 3, "Notes": 2, "Archive": 3}


class UserError(ValueError):
    """Safe, user-facing validation or permission error."""


@dataclass(frozen=True)
class Actor:
    id: str
    server_admin: bool = False


class Service:
    def __init__(self, store):
        self.store = store

    def _find(self, table, value, field="id"):
        matches = [(index, row) for index, row in self.store.rows(table)
                   if row[field] == value]
        if len(matches) > 1:
            raise UserError("Niejednoznaczny identyfikator w arkuszu.")
        return matches[0] if matches else (None, None)

    def _role(self, actor):
        if actor.server_admin:
            return 4
        _, record = self._find("Members", actor.id, "discord_id")
        return ROLES.get(record["role"], 0) if record else 0

    @staticmethod
    def _require(role, minimum):
        if role < minimum:
            raise UserError("Brak uprawnień do tej operacji.")

    def _member(self, value, minimum=2):
        _, member = self._find("Members", value, "discord_id")
        if not member or ROLES.get(member["role"], 0) < minimum:
            raise UserError("Wybierz aktywnego członka zespołu (Discord ID).")

    def _validate(self, table, record, changed=None):
        for key in REQUIRED[table]:
            if not record.get(key):
                raise UserError(f"Uzupełnij pole: {key}.")
        for key, value in record.items():
            limit = 200 if key == "title" else 4000
            if len(value) > limit:
                raise UserError(f"Pole {key} jest za długie (maks. {limit}).")
            if key in ("date", "deadline") and value:
                try:
                    if date.fromisoformat(value).isoformat() != value:
                        raise ValueError
                except ValueError:
                    raise UserError("Data musi mieć format RRRR-MM-DD.") from None
            if key in ("url", "source_url") and value:
                try:
                    url = urlsplit(value)
                    valid = (url.scheme in ("https", "http") and bool(url.hostname)
                             and not url.username and not url.password
                             and not any(c.isspace() for c in value))
                except ValueError:
                    valid = False
                if not valid:
                    raise UserError("Podaj poprawny URL HTTP(S).")
        if record.get("project_id") and (changed is None or "project_id" in changed):
            _, project = self._find("Projects", record["project_id"])
            if not project:
                raise UserError("Projekt nie istnieje.")
        for key in ("assignee_id", "coordinator_id"):
            if record.get(key) and (changed is None or key in changed):
                self._member(record[key], 3 if key == "coordinator_id" else 2)
        if table == "Members":
            value = record["discord_id"]
            if not value.isascii() or not value.isdecimal() or not 1 <= int(value) < 2**64:
                raise UserError("Niepoprawny identyfikator Discord.")
            if record["role"] not in ROLES:
                raise UserError("Rola: " + ", ".join(ROLES))
        if table == "Tasks" and (record["status"] not in TASK_STATES
                                 or record["priority"] not in PRIORITIES):
            raise UserError("Niepoprawny status lub priorytet zadania.")
        if table == "Projects" and record["status"] not in PROJECT_STATES:
            raise UserError("Niepoprawny status projektu.")

    async def create(self, actor, table, fields):
        return await self.store.run(self._create, actor, table, fields)

    def _create(self, actor, table, fields):
        role = self._role(actor)
        self._require(role, CREATE_LEVEL[table])
        if fields.get("source_url"):
            self._require(role, 3)
        allowed = EDITABLE[table] | {"source_url"}
        if table == "Members":
            allowed = {"discord_id", "role"}
        if table == "Archive":
            allowed = {"text", "source_url"}
        if set(fields) - allowed or set(fields) - set(HEADERS[table]):
            raise UserError("Nieznane pole.")
        record = {key: str(value).strip() for key, value in fields.items()}
        record["id"] = str(uuid4())
        if table == "Tasks":
            if role < 3 and record.get("assignee_id") not in (None, "", actor.id):
                raise UserError("Możesz przypisać zadanie tylko sobie.")
            now = timestamp()
            record.update(status="open", created_at=now, updated_at=now)
            record.setdefault("priority", "normal")
        if table == "Projects":
            record["status"] = "active"
        self._validate(table, record)
        if table == "Members":
            if self._find(table, record["discord_id"], "discord_id")[1]:
                raise UserError("Członek już istnieje. Użyj edytuj.")
            # Only actual Discord administrators can grant application admin.
            if record["role"] == "admin" and not actor.server_admin:
                raise UserError("Tylko administrator Discord może nadać rolę admin.")
        self.store.write(table, record, actor.id, "create")
        return record

    async def edit(self, actor, table, record_id, fields):
        return await self.store.run(self._edit, actor, table, record_id, fields)

    async def claim(self, actor, record_id):
        return await self.store.run(self._edit, actor, "Tasks", record_id,
                                    {"assignee_id": actor.id}, True)

    def _edit(self, actor, table, record_id, fields, claim=False):
        role = self._role(actor)
        self._require(role, 4 if table == "Members" else 2 if table == "Tasks" else 3)
        if not fields or set(fields) - EDITABLE[table]:
            raise UserError("Niepoprawne pole edycji.")
        index, record = self._find(table, record_id)
        if record is None:
            raise UserError("Nie znaleziono rekordu.")
        if claim and (record["assignee_id"] or record["status"] != "open"):
            raise UserError("Zadanie nie jest wolne lub otwarte.")
        if table == "Members":
            if (record["role"] == "admin" or fields.get("role") == "admin") and not actor.server_admin:
                raise UserError("Tylko administrator Discord może zmienić rolę admin.")
        elif role < 3:
            active = table == "Tasks" and record["status"] not in ("cancelled", "archived")
            own_status = (active and record["assignee_id"] == actor.id
                          and set(fields) == {"status"}
                          and fields["status"] in ("open", "in_progress", "done"))
            if not (own_status or claim):
                raise UserError("Możesz podjąć wolne zadanie lub zmienić status własnego zadania.")
        record.update({key: str(value).strip() for key, value in fields.items()})
        if table == "Tasks":
            record["updated_at"] = timestamp()
        self._validate(table, record, fields)
        self.store.write(table, record, actor.id, "claim" if claim else "edit", index)
        return record

    async def list(self, actor, table, *, page=1, filters=None):
        return await self.store.run(self._list, actor, table, page, filters or {})

    def _list(self, actor, table, page, filters):
        self._require(self._role(actor), 4 if table in ("Members", "AuditLog") else 1)
        if page < 1:
            raise UserError("Numer strony musi być dodatni.")
        rows = [row for _, row in self.store.rows(table)
                if all(row.get(key) == value for key, value in filters.items())]
        rows.reverse()
        return rows[(page - 1) * 5:page * 5], len(rows)

    async def get(self, actor, table, record_id):
        return await self.store.run(self._get, actor, table, record_id)

    def _get(self, actor, table, record_id):
        self._require(self._role(actor), 4 if table in ("Members", "AuditLog") else 1)
        _, record = self._find(table, record_id)
        if record is None:
            raise UserError("Nie znaleziono rekordu.")
        return record

    async def progress(self, actor, project_id):
        return await self.store.run(self._progress, actor, project_id)

    def _progress(self, actor, project_id):
        self._get(actor, "Projects", project_id)
        tasks = [row for _, row in self.store.rows("Tasks")
                 if row["project_id"] == project_id and row["status"] not in ("cancelled", "archived")]
        return sum(row["status"] == "done" for row in tasks), len(tasks)
