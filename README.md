# PsyBot

Bot Discord dla zespołów naukowych. Python 3.12+, discord.py i Google Sheets przez gspread. Zadania, projekty, członkowie, zasoby, spotkania, ustalenia, notatki, archiwum i audyt. Komendy Discord i menu wiadomości z kontrolą ról. Wersja źródłowa 1.0.0; runtime produkcyjny niepotwierdzony.

## Uruchomienie

Zainstaluj uv, skopiuj `.env.example` do `.env`, uzupełnij lokalnie konfigurację i uruchom `python run.py` lub `./run.sh`. Nie zapisuj sekretów w Git. Szczegóły: [instrukcja](docs/psybot-bootstrap.md).

## Rozwój

`uv run python -m unittest discover -s tests -v` oraz `uv run ruff check src/desktop/psybot tests/test_psybot_*.py`. Zobacz [ROADMAP](ROADMAP.md) i [architekturę](ARCHITECTURE.md).

