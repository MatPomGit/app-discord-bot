# Architektura PsyBot

Stan: implementacja E3.0, runtime produkcyjny NOT_RUN.

Discord Gateway → discord.py → CommandUI → Service → SheetsStore → Google Sheets. Jeden proces i dedykowany arkusz powiązany z jednym identyfikatorem serwera. Warstwa usług sprawdza rolę, dane i referencje oraz wykonuje odczyt lub modyfikację w jednej blokadzie. Magazyn przenosi synchroniczne operacje gspread poza pętlę zdarzeń. Dane i wpis AuditLog są zapisywane w jednym żądaniu batchUpdate z wartościami tekstowymi.

Kod: `src/desktop/psybot`. Konfiguracja lokalna, bez sekretów w Git. Moduły, komendy i role: [instrukcja PsyBot](docs/psybot-bootstrap.md). Szczegóły: [komponenty](docs/architecture/components.md), [przepływ danych](docs/architecture/data-flow.md) i [model zagrożeń](docs/security/threat-model.md).
