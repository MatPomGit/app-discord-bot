# ADR-0002: granice zaufania i zabezpieczenia PsyBot

**Status:** proposed (implementacja E3.0, odbiór produkcyjny oczekuje)  
**Data:** 2026-12-18  
**Kategoria:** security, privacy, architecture

## Kontekst i decyzja

Discord potwierdza tożsamość w interakcji. Bot ogranicza się do pojedynczego serwera, a Config wiąże arkusz z jego ID. Konto usługi Google ma dostęp tylko do dedykowanego arkusza i zakres Sheets API. Administrator Discord inicjuje członkostwo i zarządza rolą admin; pozostali używają ról aplikacji.

Serwis sprawdza uprawnienie, waliduje rekord i wykonuje modyfikację pod blokadą procesu. Dane i wpis audytu są jednym batchUpdate. Formularz kontekstowy przekazuje tekst wiadomości do wspólnego rejestru wyłącznie po potwierdzeniu koordynatora. Odpowiedzi są ephemeral. Treść z kanału o ograniczonym dostępie uzyskuje szerszą widoczność w arkuszu, dlatego koordynator odpowiada za wybór informacji dopuszczonych do udostępnienia.

## Alternatywy i konsekwencje

Baza transakcyjna z regułami per projekt lub kanał zapewniałaby silniejszą izolację, lecz zwiększa zakres infrastruktury. Obecny arkusz wystarcza do wspólnej organizacji niewrażliwych informacji przy jednej instancji bota i wyłączonej równoległej ręcznej edycji. Ograniczenia liczby zapytań API i wielkości arkusza trzeba ocenić w testowym środowisku. Nie stosujemy tego modelu do danych uczestników ani danych zdrowotnych.

Kontrole i dowody: [model zagrożeń](../security/threat-model.md), [przepływ danych](../architecture/data-flow.md), testy syntetyczne. Testy połączeń, odtworzenia danych i odbiór właściciela nie zostały jeszcze wykonane.
