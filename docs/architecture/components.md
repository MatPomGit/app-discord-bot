# Komponenty i interfejsy

| Moduł | Źródło (src/desktop/psybot) | Odpowiedzialność | Publiczny kontrakt | Test |
| --- | --- | --- | --- | --- |
| PsyBot | __main__.py, config.py | Konfiguracja, inicjalizacja i synchronizacja komend guild | Discord Gateway, zmienne środowiskowe | test_psybot_config.py, test_psybot_tasks.py |
| CommandUI | commands.py, tasks.py | Grupy slash, menu wiadomości, formularze i prywatne odpowiedzi | [Komendy](../psybot-bootstrap.md) | test_psybot_tasks.py |
| Service | service.py | Role, walidacja, referencje, cykl rekordów, postęp | Wewnętrzne wywołania asynchroniczne | test_psybot_service.py |
| SheetsStore | sheets.py | Nagłówki, powiązanie serwera, serializacja I/O, atomowy zapis danych i audytu | Google Sheets API, gspread | test_psybot_sheets.py |

Testy są syntetyczne. Łączność z Discord i Google Sheets nie była testowana na rzeczywistym koncie.
