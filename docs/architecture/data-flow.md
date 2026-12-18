# Przepływy i granice danych

Discord uwierzytelnia wywołującego. CommandUI używa identyfikatora użytkownika, serwera i uprawnienia administratora przekazanych w interakcji. Żądania spoza skonfigurowanego serwera są odrzucane. Menu wiadomości pobiera jedynie tekst wskazanej wiadomości po interakcji z użytkownikiem. Formularz pozwala świadomie udostępnić tekst zespołowi; bot nie nasłuchuje treści kanałów.

Service sprawdza rolę z Members i dane w jednym przebiegu pod blokadą. SheetsStore zapisuje rekordy UUID i daty jako tekst. Czas operacji UTC; terminy i spotkania jako daty ISO. Dane i audyt mają jeden atomowy batchUpdate. AuditLog zawiera czas, aktora, rodzaj operacji i UUID, bez treści rekordu. Dane Google Sheets utrzymuje właściciel arkusza. Bez automatycznego kasowania, eksportu zbiorczego i retencji czasowej.

Odpowiedzi są ephemeral; dłuższe szczegóły mogą być przekazane jako plik tekstowy. Udostępnienie zespołowi obejmuje wszystkie zarejestrowane osoby z rolą viewer lub wyższą. Administratorzy arkusza mają bezpośredni dostęp poza botem. Nie przechowujemy załączników ani sekretów użytkowników.
