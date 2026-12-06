# 001: Umiejscowienie reguły walidacji ceny i danych oferty w warstwie Modelu

* **Status:** Zaakceptowano
* **Dotyczy funkcji:** `F03` (Edycja i zatwierdzanie danych produktu)

## Kontekst i problem
W aplikacji Vendo użytkownik samodzielnie ustala ostateczną cenę sprzedawanego przedmiotu oraz edytuje jego tytuł i opis przed zapisaniem oferty w magazynie. System musi uniemożliwić zapisanie oferty z pustym tytułem/opisem lub ceną mniejszą bądź równą `0 PLN` (np. wartości ujemne). Należało zdecydować, w której warstwie architektury MVC umieścić tę regułę biznesową.

## Rozważane opcje
1. **Walidacja wyłącznie w widoku HTML (atrybuty `required` i `min="0.01"`):** Najprostsza do wdrożenia, ale łatwa do ominięcia przez wysłanie zmodyfikowanego żądania HTTP `POST` bezpośrednio do serwera.
2. **Walidacja w kontrolerze (`controllers/produkty.py`):** Chroni serwer przed błędnym żądaniem, ale miesza obsługę protokołu HTTP z regułami biznesowymi aplikacji i utrudnia testowanie logiki bez uruchamiania Flaska.
3. **Walidacja w modelu (`models/produkt.py`):** Reguła sprawdzana jest bezpośrednio w funkcji `zaktualizuj_produkt()` tuż przed wykonaniem zapytania `UPDATE` do bazy SQLite.

## Decyzja
Wybrano **Opcję 3** – utrzymanie reguł walidacji danych produktu w warstwie Modelu (`models/produkt.py`), przy zachowaniu podstawowych atrybutów formularza w widoku HTML dla wygody użytkownika.

## Skutek
* Model gwarantuje spójność danych trafiających do bazy SQLite niezależnie od źródła wywołania.
* Kontroler `controllers/produkty.py` pozostaje prosty – odbiera jedynie krotkę `(sukces, komunikat)` i decyduje o przekierowaniu lub wyświetleniu alertu.
* Regułę walidacji ceny można weryfikować automatycznymi testami jednostkowymi (`tests/test_produkt_model.py`) bez konieczności uruchamiania serwera WWW czy przeglądarki.
