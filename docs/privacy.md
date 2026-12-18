# Prywatność, pochodzenie danych i aparatury

Żadne rzeczywiste dane uczestników, nagrania, sekrety, zrzuty twarzy i wrażliwe wyniki nie należą do kodu Git.
W `config/component.json` podaj klasę danych i informacje, czy komponent działa offline, czy wysyła dane na serwer.
Rejestr urządzeń pomiarowych i kontraktów: `MatPomGit/research-autopilot/catalog/equipment/` i `docs/equipment/`.
Rejestr komputerów i sieci: `MatPomGit/homeserver-infra/docs/infrastructure/network/`.
Dla adapterów zachowaj `equipment_id`, typ/wersję SDK, jednostki, współrzędne, źródła timestampów, kalibrację, parametry i status pomiarowy.
Numer seryjny jest właściwością kanonicznego, kontrolowanego rejestru; nie publikuj go w publicznej dokumentacji bez decyzji właściciela.


## PsyBot

PsyBot utrzymuje identyfikatory Discord, role, informacje organizacyjne i linki do źródeł w dedykowanym arkuszu Google Sheets. Dane przechodzą przez Discord i Google Sheets API. Dostęp jest wspólny dla zespołu (z wyjątkiem rejestru członków i audytu, dostępnych administratorom). Użytkownik może świadomie zapisać treść wskazanej wiadomości w formularzu. Nie zapisuj danych badawczych, informacji zdrowotnych ani poufnej korespondencji.

Właściciel arkusza odpowiada za kopię zapasową, zasady retencji i usunięcie danych po zatwierdzeniu. Bot nie usuwa automatycznie zapisów. Szczegóły: [przepływ danych](architecture/data-flow.md).
