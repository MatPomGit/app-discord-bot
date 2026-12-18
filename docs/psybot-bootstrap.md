# PsyBot: konfiguracja i funkcje E3.0

Bot organizuje pracę zespołu naukowego w jednym serwerze Discord. Jeden proces obsługuje wspólny arkusz Google Sheets. Dane nie są przeznaczone do publicznego udostępniania.

## Uruchomienie

1. Zainstaluj Python 3.12+ i uv. Skopiuj .env.example jako .env.
2. Ustaw lokalnie token bota, identyfikator serwera i arkusza oraz ścieżkę klucza konta usługi Google. Udostępnij wyłącznie dedykowany arkusz temu kontu z prawem edycji.
3. Zainstaluj aplikację Discord z zakresami bot i applications.commands. Nie nadawaj botowi Administrator. Wystarczą uprawnienia kanałów wymagane do interakcji. Bot używa nieuprzywilejowanego intentu Guilds, a nie Message Content.
4. Uruchom `python run.py` albo `./run.sh`. Alternatywnie użyj `uv run python -m psybot`.
5. Administrator serwera rejestruje zespół poleceniem `/czlonek dodaj` i wybiera rolę.

Pierwszy start tworzy brakujące zakładki i sprawdza istniejące nagłówki. W pustym arkuszu zapisuje Config: guild_id. Jeśli arkusz z poprzedniej wersji zawiera dane, administrator musi najpierw sprawdzić właściwy serwer i wpisać w Config wiersz guild_id z jego ID. Błędne lub podwójne przypisanie zatrzymuje start. Nie nadpisuj istniejących danych ani nie uruchamiaj dwóch instancji na jednym arkuszu.

## Role

| Rola | Uprawnienia |
| --- | --- |
| disabled lub brak rejestracji | Brak odczytu i zapisu |
| viewer | Odczyt danych zespołu z wyjątkiem Members i AuditLog |
| member | Odczyt oraz tworzenie zadań, zasobów i notatek. Podejmowanie wolnych zadań i zmiana statusu własnych aktywnych zadań |
| coordinator | Wszystkie operacje członka oraz zarządzanie projektami, zadaniami, spotkaniami, ustaleniami, zasobami, notatkami i archiwum. Zapis treści wiadomości |
| admin | Uprawnienia koordynatora, lista członków, zarządzanie rolami i odczyt audytu. Nie nadaje ani nie zmienia roli admin |
| Administrator Discord | Pełne uprawnienia PsyBot, w tym nadawanie i zmiana roli admin. Nie wymaga wpisu w Members |

Role PsyBot są niezależne od ról Discord. Po zmianie roli efekt dotyczy kolejnej operacji; disabled odbiera dostęp. Aktualizację weryfikuje usługa wewnątrz blokady magazynu. Odpowiedzi są prywatne dla wywołującego (ephemeral). Wszystkie zarejestrowane osoby mają dostęp do wspólnych rekordów; nie ma osobnych uprawnień dla projektów i kanałów. Dane w arkuszu są dostępne również dla jego edytorów.

## Komendy

Każdy rekord posiada UUID. Kopiuj ID z listy lub odpowiedzi. Każda lista ma strony po pięć rekordów i szczegóły przez pokaz.

| Grupa | Komendy i pola |
| --- | --- |
| /zadanie | dodaj, lista (projekt, status, moje, strona), edytuj, przypisz, podejmij, status, pokaz |
| /projekt | dodaj, edytuj, koordynator, postep, lista, pokaz |
| /czlonek | dodaj, rola, lista, pokaz |
| /zasob | dodaj (nazwa, url, typ), edytuj, lista, pokaz |
| /spotkanie | dodaj (data, agenda, uczestnicy), edytuj, lista, pokaz |
| /ustalenie | dodaj (tresc, projekt), edytuj, lista, pokaz |
| /notatka | dodaj (tresc, projekt), edytuj, lista, pokaz |
| /archiwum | dodaj (tresc, url), lista, pokaz |
| /audyt | lista, pokaz |
| /psybot | Stan procesu po inicjalizacji magazynu |

Daty: RRRR-MM-DD. Priorytety: low, normal, high, urgent. Status zadania: open, in_progress, done, cancelled, archived. Projekt: active, completed, archived. Postęp: done / wszystkie zadania projektu z pominięciem cancelled i archived. Przypisuj aktywnych członków, a na koordynatora projektu osobę z rolą coordinator lub admin. W edycji zasobu dozwolone pola: title, type, url; spotkania: date, participants, agenda; ustalenia i notatki: project_id, text. Puste opcjonalne pole usuwa przypisanie lub opis. Archiwizacja stanu zadania/projektu zachowuje jego rekord; archiwum informacji przechowuje odrębne wpisy.

## Menu kontekstowe wiadomości

Kliknij wiadomość prawym przyciskiem, wybierz Aplikacje, a następnie Utwórz zadanie PsyBot, Zapisz notatkę PsyBot, Zapisz ustalenie PsyBot, Archiwizuj w PsyBot lub Dodaj zasób PsyBot. Formularz pozwala skorygować treść i potwierdzić jej udostępnienie zespołowi. Zapis wymaga co najmniej roli coordinator. Zachowywany jest link źródłowy, a nie plik załącznika. Zasób zawiera tytuł, wskazany URL oraz link do wiadomości. Nie zapisuj korespondencji prywatnej, danych studentów, uczestników ani innych danych wymagających odrębnych zabezpieczeń.

## Weryfikacja

```bash
uv run python -m unittest discover -s tests -v
uv run ruff check src/desktop/psybot tests/test_psybot_*.py
```

Testy korzystają z syntetycznego arkusza i interakcji Discord. Test połączenia z rzeczywistym środowiskiem, niezależne zatwierdzenie i przypięty lockfile pozostają osobnymi krokami. Brak automatycznych powiadomień i kalendarza; spotkania są rejestrem planu i agendy.
