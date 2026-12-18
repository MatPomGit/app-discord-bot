# Model zagrożeń PsyBot E3.0

Ocena implementacji. Walidacja runtime i niezależna ocena produkcyjna NOT_RUN.

| Zagrożenie | Kontrola | Dowód i ryzyko rezydualne |
| --- | --- | --- |
| Obcy serwer lub błędnie wybrany arkusz | Kontrola guild_id, Config i synchronizacja tylko na jednym serwerze | test_psybot_tasks.py, test_psybot_sheets.py; administrator arkusza może zmienić przypisanie |
| Podszycie lub eskalacja roli | Id aktora z interakcji; deny-by-default; admin wyłącznie z uprawnień Discord lub Members, nadawanie roli admin tylko przez administratora Discord | test_psybot_service.py; utrata konta Discord lub klucza Google pozostaje ryzykiem |
| Zapis formuły lub aktywnych wzmianek | stringValue w API Sheets, RAW przy inicjalizacji, brak wzmianek w odpowiedziach | test_psybot_sheets.py; eksport arkusza do innych narzędzi wymaga osobnej oceny |
| Wyścig lub częściowa modyfikacja | Jedna blokada procesu, audit i rekord w jednym żądaniu batchUpdate | testy syntetyczne; drugi proces i ręczna edycja mogą naruszyć spójność, a niejednoznaczny błąd sieci wymaga kontroli przed ponowieniem |
| Wyciek wiadomości | Tylko kontekst wskazanej wiadomości, formularz, rola coordinator, odpowiedzi ephemeral | test_psybot_tasks.py; wszyscy członkowie mają dostęp do wspólnego arkusza, brak ACL per kanał/projekt |
| Utrata danych/sekretu | Dedykowany arkusz, lokalny ignorowany klucz, brak operacji usuwania, kopia zapasowa przed zmianą | Procedura w runbook; brak zwalidowanego odtwarzania i polityki retencji |

Przed użyciem danych rzeczywistych ustal zasady retencji, dostępu do arkusza i obsługi incydentów. Nie zapisuj danych badawczych, zdrowotnych ani danych studentów w rejestrze zespołowym.
