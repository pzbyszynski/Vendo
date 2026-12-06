# Architektura MVC – Projekt Vendo

## Moduły i odpowiedzialności (Wersja działająca – v1.0)
* **Punkt startowy:** [app.py](../app.py) – inicjalizuje aplikację Flask oraz rejestruje Blueprint kontrolera produktów.
* **Kontroler:** [produkty.py](../controllers/produkty.py) – odbiera żądania HTTP (`GET /`, `GET/POST /nowy`, `GET/POST /edycja/<id>`, `POST /usun/<id>`), pobiera dane z formularzy, wywołuje funkcje modelu i przekazuje wynik do szablonów lub przekierowań.
* **Model:** [produkt.py](../models/produkt.py) – realizuje logikę biznesową (generowanie propozycji AI, walidację tytułu, opisu oraz ceny `> 0 PLN`) i wykonuje parametryzowane zapytania SQL przez moduł połączenia.
* **Warstwa bazy danych:** [db.py](../db.py) oraz [init_db.py](../init_db.py) – zarządzają połączeniem z lokalną bazą SQLite (`vendo.db`) z włączoną kontrolą kluczy obcych (`PRAGMA foreign_keys = ON`) oraz schematem tabel `uzytkownik`, `produkt` i `zdjecie_produktu`.
* **Widoki:** [base.html](../templates/base.html) oraz katalog [templates/produkty/](../templates/produkty/) (`w01_magazyn.html`, `w02_nowy_ai.html`, `w03_edycja.html`) – odpowiadają za prezentację listy magazynu, formularzy oraz komunikatów błędów i sukcesu.
* **Testy jednostkowe:** [test_produkt_model.py](../tests/test_produkt_model.py) – weryfikują reguły walidacji w modelu na izolowanej, tymczasowej bazie SQLite.

## Elementy planowane (Iteracja v2 – poza obecnym kodem)
* **Moduł przesyłek (`models/przesylka.py`, `controllers/przesylki.py`):** Generowanie etykiet kurierskich PDF (`F05`) oraz zamawianie odbiorów kurierskich (`F06`) na podstawie nowej tabeli `przesylka`.
* **Moduł analityki (`W04`):** Zestawienie zysków ze sprzedaży produktów o statusie `Sprzedany` (`F07`).

## Zależności między modułami
* Kontroler wywołuje funkcje z Modelu i renderuje Widoki HTML.
* Model korzysta z modułu `db.py` do odczytu i zapisu rekordów w bazie SQLite.
* Widoki są niezależne od bazy danych – otrzymują wyłącznie gotowe zmienne przekazane przez Kontroler.

```mermaid
flowchart LR
    U[Użytkownik] --> K[Kontroler: controllers/produkty.py]
    K --> M[Model: models/produkt.py]
    M --> DB[Moduł DB: db.py]
    DB --> SQL[(Baza SQLite: vendo.db)]
    K --> W[Widok: templates/produkty/]
```
