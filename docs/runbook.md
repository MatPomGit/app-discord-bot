# Instrukcja operacyjna (runbook)

Status: NOT_DEPLOYED. Konfiguracja: [PsyBot](psybot-bootstrap.md).

## Start i zatrzymanie

Uruchom `python run.py` lub `./run.sh`; alternatywnie `uv run python -m psybot`. Zatrzymaj Ctrl+C przed zmianą kodu lub arkusza. Nie uruchamiaj dwóch instancji. Instalacja runtime wymaga dostępu do pakietów Python i lokalnego środowiska; lockfile pozostaje do przygotowania.

## Smoke test przed wdrożeniem

Użyj osobnego serwera i pustego arkusza testowego. Po synchronizacji sprawdź /psybot, zarejestruj członka, utwórz projekt i zadanie, podejmij zadanie, zmień status i odczytaj postęp. Zapisz testową wiadomość przez menu. Potwierdź zgodność rekordów i AuditLog. Użytkownik bez rejestracji nie powinien móc odczytać ani dodać danych. Weryfikuj bez rzeczywistych danych osobowych.

## Diagnostyka i rollback

Błędy inicjalizacji: sprawdź dostęp konta usługi, identyfikator serwera, zgodność Config i nagłówków. Nie usuwaj ani automatycznie nie naprawiaj istniejących zakładek. Logi komend zawierają typ błędu bez payloadu. Nie publikuj tokenów i prywatnych logów. Po niejednoznacznym błędzie transportu sprawdź listę i audyt przed ponownym zapisem; nie ponawiaj automatycznie.

Przed aktualizacją zabezpiecz kopię arkusza i odnotuj aktualny SHA. Cofnij wersję przez zatrzymanie procesu i uruchomienie ostatniej potwierdzonej wersji; zachowaj kopię danych. Starsza wersja nie gwarantuje wymuszania nowych ról, więc nie uruchamiaj jej na dostępnym dla użytkowników serwerze bez oceny ryzyka. Przywracaj dane tylko po uzgodnieniu utraty późniejszych zapisów.
