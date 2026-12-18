# Topologia uruchomienia i wdrożenia

**Status: NOT_DEPLOYED.** Python 3.12+, jeden proces PsyBot, połączenia wychodzące do Discord Gateway/API i Google Sheets API (TLS). Brak serwera HTTP i publicznego portu. Lokalny plik .env oraz klucz konta Google poza Git. Jeden dedykowany arkusz dla jednego serwera; Config wiąże jego identyfikator.

Testy w izolowanym środowisku bez poświadczeń. Docelowy host i procedura usługi nie zostały potwierdzone. Przed wdrożeniem wykonaj kopię arkusza, sprawdź wersję i przeprowadź smoke test z [runbook](../runbook.md). Nie uruchamiaj jednocześnie dwóch instancji ani nie edytuj arkusza podczas operacji bota.
