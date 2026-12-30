import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

import services.storage as storage
from models.customer import Customer


class CustomersStorageTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.original_data = storage.CUSTOMERS_FILE
        self.original_default = storage.BUNDLED_CUSTOMERS_FILE
        storage.CUSTOMERS_FILE = self.temp_dir / "customers.json"
        storage.BUNDLED_CUSTOMERS_FILE = self.temp_dir / "default_customers.json"

    def tearDown(self):
        storage.CUSTOMERS_FILE = self.original_data
        storage.BUNDLED_CUSTOMERS_FILE = self.original_default
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_load_customers_returns_empty_when_missing(self):
        self.assertEqual(storage.load_customers(), [])

    def test_save_and_load_roundtrip(self):
        customers = [
            Customer(name="Ana Perez", phone="6141234567", address="Calle 1", notes="Renta de mesas"),
            Customer(name="Luis Carrillo", phone="", address="", notes=""),
        ]
        storage.save_customers(customers)

        loaded = storage.load_customers()
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].name, "Ana Perez")
        self.assertEqual(loaded[0].phone, "6141234567")
        self.assertEqual(loaded[0].notes, "Renta de mesas")
        self.assertEqual(loaded[1].name, "Luis Carrillo")
        self.assertEqual(loaded[1].phone, "")

    def test_load_customers_tolerates_corrupt_file(self):
        storage.CUSTOMERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        storage.CUSTOMERS_FILE.write_text("{esto no es json", encoding="utf-8")
        self.assertEqual(storage.load_customers(), [])

    def test_upsert_creates_new_customer(self):
        customers = []
        guardado = storage.upsert_customer(
            customers, Customer(name="Ana Perez", phone="6141234567")
        )

        self.assertEqual(len(customers), 1)
        self.assertIs(guardado, customers[0])
        self.assertEqual(guardado.phone, "6141234567")

    def test_upsert_fills_empty_fields_of_saved_customer(self):
        customers = [Customer(name="Ana Perez")]

        guardado = storage.upsert_customer(
            customers,
            Customer(name="Ana Perez", phone="6141234567", address="Calle 1"),
        )

        self.assertEqual(len(customers), 1)
        self.assertEqual(guardado.phone, "6141234567")
        self.assertEqual(guardado.address, "Calle 1")

    def test_upsert_never_overwrites_existing_data(self):
        customers = [
            Customer(name="Ana Perez", phone="6141234567", address="Calle 1")
        ]

        # Ticket con otro teléfono y otra dirección de entrega
        guardado = storage.upsert_customer(
            customers,
            Customer(name="Ana Perez", phone="6149999999", address="Av. Entrega 22"),
        )

        self.assertEqual(len(customers), 1)
        self.assertEqual(guardado.phone, "6141234567")
        self.assertEqual(guardado.address, "Calle 1")

    def test_upsert_matches_name_ignoring_case_and_spaces(self):
        customers = [Customer(name="Ana Perez", phone="6141234567")]

        guardado = storage.upsert_customer(
            customers, Customer(name="ANA   perez", phone="6149999999")
        )

        self.assertEqual(len(customers), 1)
        self.assertEqual(guardado.phone, "6141234567")
        self.assertEqual(guardado.name, "Ana Perez")


if __name__ == "__main__":
    unittest.main()
