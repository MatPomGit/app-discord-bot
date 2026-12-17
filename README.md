# PsyBot

Bot Discord dla zespołów naukowych. Python 3.12+, discord.py i planowana integracja Google Sheets przez gspread. Wersja źródłowa 0.1.0; bez potwierdzenia runtime.

## Uruchomienie

Zainstaluj uv, skopiuj `.env.example` do `.env`, uzupełnij lokalnie konfigurację i uruchom `python run.py` lub `./run.sh`. Nie zapisuj sekretów w Git. Szczegóły: [instrukcja](docs/psybot-bootstrap.md).

## Rozwój

`uv run pytest tests/test_psybot_config.py` oraz `uv run ruff check src/desktop/psybot tests/test_psybot_config.py`. Zobacz [ROADMAP](ROADMAP.md) i [architekturę](ARCHITECTURE.md).
