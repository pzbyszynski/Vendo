# Przepływy funkcji i weryfikacja – Projekt Vendo

## F03: Edycja i zatwierdzanie danych produktu (walidacja ceny)

* **Cel funkcji:** Umożliwienie sprzedawcy edycji tytułu, opisu, statusu oraz ustawienia ostatecznej ceny sprzedaży produktu przed zapisaniem go w magazynie.
* **Punkt startowy (Widok):** `W03` ([w03_edycja.html](../templates/produkty/w03_edycja.html)), dostępny po kliknięciu *„Edycja / Szczegóły”* na karcie produktu w `W01` lub automatycznie po wygenerowaniu szkicu w `W02`.
* **Trasa i Kontroler:** `POST /edycja/<id>` w pliku [produkty.py](../controllers/produkty.py) (funkcja `w03_edycja`).
* **Dane wejściowe z formularza:** `ostateczny_tytul` (tekst), `ostateczna_cena` (liczba), `status` (`Szkic` / `Aktywny` / `Sprzedany`), `ostateczny_opis` (tekst).
* **Przepływ danych:**
  1. Kontroler `w03_edycja` odbiera dane metodą `POST` i przekazuje je do funkcji modelu `zaktualizuj_produkt()` w [produkt.py](../models/produkt.py).
  2. Model weryfikuje reguły biznesowe: tytuł i opis nie mogą być puste, a `ostateczna_cena` musi być poprawną liczbą większą od `0.00`.
  3. **Sukces:** Model wykonuje parametryzowane zapytanie `UPDATE produkt SET ... WHERE id = ? AND uzytkownik_id = ?` w bazie SQLite i zwraca `(True, "Zapisano pomyślnie zmiany w produkcie.")`. Kontroler zapisuje komunikat `flash` i przekierowuje użytkownika na listę `W01` (`GET /`).
  4. **Błąd walidacji:** Model przerywa działanie bez zapisu do bazy i zwraca `(False, komunikat_bledu)`. Kontroler wyświetla komunikat błędu na czerwonym tle i ponownie renderuje formularz `W03`.

---

### Scenariusze sprawdzenia i wyniki prób (F03)

Stan początkowy przed każdą próbą: w bazie `vendo.db` istnieje produkt o `id = 1` (*„Kurtka sportowa Nike Vintage M”*, cena `149.99 PLN`, status `Aktywny`) przypisany do użytkownika demo `id = 1`.

| Próba | Dane wejściowe | Oczekiwany wynik | Faktyczny wynik | Status |
| :--- | :--- | :--- | :--- | :--- |
| **1. Poprawna edycja** | Tytuł: `Kurtka Nike Vintage`, Opis: `Stan idealny`, Cena: `129.99`, Status: `Aktywny` | Zapis zmian w bazie SQLite, komunikat sukcesu i przekierowanie na listę `W01` z widoczną nową ceną `129.99 PLN`. | Rekord został zaktualizowany w `vendo.db`, wyświetlono zielony alert sukcesu, a na liście `W01` pojawiła się cena `129.99 PLN`. | **Działa** |
| **2. Błędna cena (<= 0)** | Tytuł: `Kurtka Nike Vintage`, Opis: `Stan idealny`, Cena: `-20.00`, Status: `Aktywny` | Odrzucenie zapisu przez model, brak zmian w bazie SQLite oraz wyświetlenie komunikatu: *„Cena musi być wartością wyższą niż 0 PLN!”*. | Zapis został zablokowany, w bazie pozostała poprzednia kwota `129.99 PLN`, a w widoku `W03` wyświetlono czerwony komunikat błędu. | **Działa** |

---

### Zapis współpracy z agentem (Polecenie i decyzja zespołu)

* **Użyte polecenie dla agenta:**
  > „Przeczytaj AGENTS.md, mapę MVC w docs/architektura-mvc.md oraz kod funkcji F03 w models/produkt.py i controllers/produkty.py. Sprawdź, czy reguła walidacji ceny jest poprawnie odseparowana od kontrolera. Ponieważ podział MVC jest już zgodny z planem, przygotuj plan dodania testu jednostkowego reguły modelu w tests/test_produkt_model.py. Na razie nie edytuj plików.”
* **Propozycja agenta i decyzja zespołu:**
  * Agent potwierdził, że walidacja ceny (`cena_val <= 0`) znajduje się już w modelu `zaktualizuj_produkt()`, i zaproponował dopisanie 3 testów jednostkowych z użyciem wbudowanego modułu `unittest` oraz tymczasowej bazy SQLite (`tempfile`), aby nie modyfikować produkcyjnego pliku `vendo.db`.
  * **Decyzja:** Zespół zaakceptował plan w całości. Wybór standardowej biblioteki `unittest` pozwolił uruchamiać testy poleceniem `python -m unittest discover -s tests -v` bez konieczności instalowania dodatkowych paczek w środowisku `.venv`.
