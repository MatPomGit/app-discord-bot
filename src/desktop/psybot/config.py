import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    token: str = field(repr=False)
    guild_id: int
    spreadsheet_id: str
    credentials: str

    @classmethod
    def load(cls):
        load_dotenv()
        names = ("DISCORD_TOKEN", "DISCORD_GUILD_ID", "GOOGLE_SPREADSHEET_ID",
                 "GOOGLE_APPLICATION_CREDENTIALS")
        values = [os.getenv(name, "").strip() for name in names]
        missing = [name for name, value in zip(names, values) if not value]
        if missing:
            raise ValueError("Missing configuration: " + ", ".join(missing))
        if not values[1].isascii() or not values[1].isdigit() or int(values[1]) <= 0:
            raise ValueError("DISCORD_GUILD_ID must be a positive numeric ID")
        return cls(values[0], int(values[1]), values[2], values[3])
