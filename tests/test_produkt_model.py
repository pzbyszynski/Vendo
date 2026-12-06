import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import models.produkt as produkt_model


class TestWalidacjaProduktu(unittest.TestCase):
    def setUp(self):
        """Tworzy izolowaną tymczasową bazę SQLite przed każdym testem."""
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute('''
            CREATE TABLE uzytkownik (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                haslo_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        conn.execute('''
            CREATE TABLE produkt (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uzytkownik_id INTEGER NOT NULL,
                kod_kreskowy TEXT,
                slowo_kluczowe TEXT,
                ai_tytul TEXT,
                ai_opis TEXT,
                ai_cena REAL,
                ostateczny_tytul TEXT NOT NULL,
                ostateczny_opis TEXT NOT NULL,
                ostateczna_cena REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Szkic',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (uzytkownik_id) REFERENCES uzytkownik (id) ON DELETE CASCADE
            );
        ''')
        conn.execute("INSERT INTO uzytkownik (id, email, haslo_hash) VALUES (1, 'test@vendo.pl', 'hash');")
        conn.execute('''
            INSERT INTO produkt (id, uzytkownik_id, ostateczny_tytul, ostateczny_opis, ostateczna_cena, status)
            VALUES (1, 1, 'Kurtka testowa', 'Opis testowy', 100.0, 'Szkic');
        ''')
        conn.commit()
        conn.close()

    def tearDown(self):
        """Usuwa tymczasową bazę po zakończeniu testu."""
        os.close(self.db_fd)
        os.remove(self.db_path)

    def _get_test_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def test_poprawna_edycja_produktu(self):
        """Próba poprawna: aktualizacja tytułu, opisu, ceny > 0 oraz statusu."""
        with patch('models.produkt.get_db_connection', side_effect=self._get_test_conn):
            sukces, komunikat = produkt_model.zaktualizuj_produkt(
                1, 1, "Kurtka Nike Vintage", "Stan bardzo dobry", "129.99", "Aktywny"
            )
            self.assertTrue(sukces)
            self.assertEqual(komunikat, "Zapisano pomyślnie zmiany w produkcie.")

    def test_odrzucenie_ujemnej_ceny(self):
        """Próba błędna: odrzucenie ceny <= 0 PLN przez regułę w modelu."""
        with patch('models.produkt.get_db_connection', side_effect=self._get_test_conn):
            sukces, komunikat = produkt_model.zaktualizuj_produkt(
                1, 1, "Kurtka Nike Vintage", "Stan bardzo dobry", "-20.00", "Aktywny"
            )
            self.assertFalse(sukces)
            self.assertEqual(komunikat, "Cena musi być wartością wyższą niż 0 PLN!")

    def test_odrzucenie_pustego_tytulu(self):
        """Próba błędna: odrzucenie pustego tytułu oferty."""
        with patch('models.produkt.get_db_connection', side_effect=self._get_test_conn):
            sukces, komunikat = produkt_model.zaktualizuj_produkt(
                1, 1, "   ", "Opis", "50.00", "Aktywny"
            )
            self.assertFalse(sukces)
            self.assertEqual(komunikat, "Tytuł i opis nie mogą być puste!")


if __name__ == '__main__':
    unittest.main()
