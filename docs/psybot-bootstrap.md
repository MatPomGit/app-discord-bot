# PsyBot: E0–E2

Cel: organizacja zespołów naukowych. MVP: zadania i menu wiadomości; kolejne moduły: projekty, zasoby, spotkania, ustalenia, notatki i archiwum.

Architektura: Discord Gateway -> discord.py -> usługi -> gspread -> dedykowany arkusz dla jednego serwera. Jeden proces; planowane asyncio.to_thread i serializacja zapisów. Zakładki: Tasks, Projects, Members, Resources, Meetings, Decisions, Notes, Archive, Config, AuditLog. Planowane UUID, kontrola ról, zapis RAW i inicjalizacja bez nadpisywania danych.

Kod w src/desktop/psybot zgodnie z AGENTS.md. E2 dostarcza konfigurację i polecenie statusowe; integracja Sheets i zadania pozostają E3/E4.

## Uruchomienie (do weryfikacji)

Python 3.12+, uv. Skopiuj .env.example do .env, ustaw lokalne dane. Wygeneruj świeży token Discord, użyj identyfikatora serwera, udostępnij arkusz kontu usługi Google. Klucz JSON trzymaj w ignorowanym katalogu credentials/. Nie publikuj sekretów.

    uv sync
    uv run python -m psybot
    uv run pytest
    uv run ruff check src/desktop/psybot

Nie wdrażano ani nie testowano połączeń produkcyjnych. Lockfile, integracja, review i CI wymagają weryfikacji przed scaleniem. Rollback: zamknięcie PR bez zmian main.
