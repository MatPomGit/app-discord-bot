# Architektura PsyBot

Stan: szkielet, integracja produkcyjna NOT_RUN.

Discord Gateway → discord.py → planowana warstwa usług → gspread → Google Sheets. Jeden proces i dedykowany arkusz dla jednego serwera. Kod w `src/desktop/psybot`. Konfiguracja lokalna, bez sekretów w Git. Planowane operacje Sheets poza pętlą zdarzeń i serializacja zapisów. Szczegóły zakresu: [E0–E2](docs/psybot-bootstrap.md).
