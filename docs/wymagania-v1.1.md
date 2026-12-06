# Wymagania wersji 1.1

Kolejność: F08 przed F09, bo F08 realizuje wyłącznie odczyt i filtrowanie danych na istniejącej strukturze bazy SQLite bez zmiany schematu tabel, natomiast F09 wymaga modyfikacji tabeli `produkt` o nową kolumnę oraz dodania nowej reguły walidacji zapisu w modelu.

## F08 Wyszukiwanie produktów po frazie w magazynie

Potrzeba i źródło: W obecnej wersji v1.0 na widoku listy produktów (`W01`) użytkownik może filtrować asortyment wyłącznie po statusie (*Szkic*, *Aktywny*, *Sprzedany*). Przy większej liczbie zapisanych przedmiotów odnalezienie konkretnej rzeczy (np. określonej marki lub modelu) wymaga ręcznego przeglądania całej listy – jest to nasza własna obserwacja z testowania ścieżki magazynu w MVP 1.0 (w `docs/roadmap-v1.md` pasek wyszukiwania był przewidziany w widoku `W01`, ale nie wszedł do kodu v1.0).
Użytkownik: jako sprzedawca chcę wyszukiwać produkty po wpisaniu fragmentu nazwy lub słowa kluczowego na liście magazynu, aby szybciej odnaleźć konkretny przedmiot bez przeglądania wszystkich pozycji.
W zakresie: Pole wyszukiwania tekstowego na widoku `W01`, dopasowanie fragmentu tekstu (bez rozróżniania wielkości liter) w kolumnach `ostateczny_tytul` i `slowo_kluczowe` oraz wyświetlanie pasujących rekordów użytkownika demo nr 1.
Poza zakresem: Filtrowanie po przedziale cenowym, sortowanie wyników po dacie dodania, podpowiedzi autouzupełniania oraz przeszukiwanie długich opisów ofert.
Powiązanie z architekturą: Widok `templates/produkty/w01_magazyn.html` (formularz `GET`), kontroler `controllers/produkty.py` (funkcja `w01_magazyn`), model `models/produkt.py` (rozszerzenie funkcji `pobierz_produkty`). Struktura bazy danych `vendo.db` pozostaje bez zmian.
Zależność od drugiej funkcji: Brak – wyszukiwanie działa niezależnie na istniejących produktach.

| Kryterium | Stan początkowy | Działanie | Oczekiwany wynik |
| :--- | :--- | :--- | :--- |
| F08-K1 typowy | W magazynie użytkownika nr 1 zapisane są dwa produkty: „Kurtka sportowa Nike Vintage M” oraz „Bluza Adidas XL”. | Użytkownik na widoku `W01` wpisuje w pole wyszukiwania frazę `Nike` i klika przycisk „Szukaj”. | Lista na ekranie `W01` zawęża się i wyświetla wyłącznie 1 produkt: „Kurtka sportowa Nike Vintage M”. |
| F08-K2 błędny | W magazynie użytkownika nr 1 znajdują się 2 produkty, a pole wyszukiwania na widoku `W01` jest puste (lub zawiera same spacje). | Użytkownik naciska przycisk „Szukaj” bez wpisania wyszukiwanej frazy. | Na ekranie `W01` pojawia się komunikat „Wpisz frazę do wyszukania”, a lista produktów pozostaje bez zmian (wyświetla wszystkie 2 produkty). |
| F08-K3 brzegowy | W magazynie użytkownika nr 1 nie ma żadnego produktu zawierającego słowo `Zegarek`. | Użytkownik wpisuje w pole wyszukiwania frazę `Zegarek` i klika przycisk „Szukaj”. | Lista produktów nie wyświetla żadnych kart, a na ekranie `W01` pojawia się komunikat „Brak produktów spełniających kryteria wyszukiwania”. |

---

## F09 Zapis prywatnej notatki magazynowej przy produkcie

Potrzeba i źródło: Podczas przygotowywania rzeczy do sprzedaży sprzedawca potrzebuje zanotować roboczą informację techniczną (np. numer kartonu, w którym leży ubranie, lub cenę jego zakupu), która nie powinna trafić do publicznego opisu ogłoszenia. W wersji v1.0 tabela `produkt` zawiera wyłącznie pole `ostateczny_opis`, co zmusza użytkownika do zapisywania takich uwag w zewnętrznym pliku – wynika to z bezpośredniej obserwacji formularza edycji `W03` podczas testów MVP 1.0.
Użytkownik: jako sprzedawca chcę zapisać krótką prywatną notatkę przy produkcie w widoku jego edycji, aby pamiętać o miejscu przechowywania przedmiotu lub jego koszcie zakupu bez mieszania tych danych z opisem oferty.
W zakresie: Dodanie opcjonalnego pola tekstowego `notatka_prywatna` o długości od 0 do 150 znaków (zapis pustego pola czyści notatkę) w formularzu `W03` oraz utrwalenie jej w bazie SQLite dla istniejących i nowych produktów.
Poza zakresem: Wyświetlanie treści notatki na kafelkach na głównej liście `W01`, historia edycji notatek oraz załączanie plików lub zdjęć do notatki.
Powiązanie z architekturą: Widok `templates/produkty/w03_edycja.html` (nowe pole formularza), kontroler `controllers/produkty.py` (`w03_edycja`), model `models/produkt.py` (reguła maksymalnej długości 150 znaków i zapis w `zaktualizuj_produkt`), schemat bazy w `init_db.py` (nowa kolumna `notatka_prywatna TEXT` w tabeli `produkt` z zachowaniem dotychczasowych rekordów).
Zależność od drugiej funkcji: Brak – notatkę można dodawać i edytować w `W03` niezależnie od działania wyszukiwarki `F08`.

| Kryterium | Stan początkowy | Działanie | Oczekiwany wynik |
| :--- | :--- | :--- | :--- |
| F09-K1 typowy | Produkt o `id = 1` („Kurtka sportowa Nike Vintage M”) ma puste pole notatki prywatnej. | Użytkownik otwiera `W03` dla produktu `id = 1`, wpisuje w pole notatki `Karton nr 2, kupiona za 40 zl` i klika „Zapisz zmiany w magazynie”. | System zapisuje notatkę w bazie SQLite, wyświetla komunikat sukcesu, a po ponownym otwarciu `W03` dla produktu `id = 1` widoczna jest treść `Karton nr 2, kupiona za 40 zl`. |
| F09-K2 błędny | Produkt o `id = 1` ma zapisaną notatkę `Karton nr 2`. | Użytkownik w widoku `W03` wpisuje w pole notatki ciąg 151 liter `A` i klika „Zapisz zmiany w magazynie”. | Model odrzuca zapis, wyświetla się czerwony komunikat błędu „Notatka prywatna może mieć maksymalnie 150 znaków!”, a po odświeżeniu w bazie nadal widnieje poprzednia treść `Karton nr 2`. |
| F09-K3 brzegowy | Produkt o `id = 1` ma puste pole notatki prywatnej. | Użytkownik w widoku `W03` wpisuje w pole notatki dokładnie 150 liter `A` i klika „Zapisz zmiany w magazynie”. | System akceptuje i zapisuje notatkę w bazie SQLite, a po ponownym otwarciu widoku `W03` w polu widoczne jest wszystkie 150 znaków. |
