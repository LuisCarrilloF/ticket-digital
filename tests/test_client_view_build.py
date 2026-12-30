import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

import services.storage as storage
from models.business import Business
from models.customer import Customer
from views.client_view import ClientView


class FakePage:
    """Página mínima para construir la vista sin arrancar Flet."""

    def __init__(self):
        self.controls = []
        self.bgcolor = None

    def add(self, *controls):
        self.controls.extend(controls)

    def update(self):
        pass


class ClientViewBuildTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.original_data = storage.CUSTOMERS_FILE
        self.original_default = storage.BUNDLED_CUSTOMERS_FILE
        storage.CUSTOMERS_FILE = self.temp_dir / "customers.json"
        storage.BUNDLED_CUSTOMERS_FILE = self.temp_dir / "default_customers.json"
        self.business = Business(name="Diversiones Santa Ana", description="Renta", logo="")

    def tearDown(self):
        storage.CUSTOMERS_FILE = self.original_data
        storage.BUNDLED_CUSTOMERS_FILE = self.original_default
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_view_builds_without_saved_customers(self):
        view = ClientView(FakePage(), self.business)

        self.assertIsNone(view.selected_customer)
        self.assertEqual(len(view.seccion_clientes.controls), 1)

    def test_view_builds_with_saved_customers(self):
        storage.save_customers(
            [
                Customer(name="Ana Perez", phone="6141234567", address="Calle 1"),
                Customer(name="Luis Carrillo"),
            ]
        )

        view = ClientView(FakePage(), self.business)

        self.assertEqual(len(view.customers), 2)
        self.assertEqual(len(view.seccion_clientes.controls), 2)

    def test_selecting_customer_fills_the_form(self):
        guardado = Customer(
            name="Ana Perez",
            phone="6141234567",
            address="Calle 1",
            notes="Renta de mesas",
        )
        view = ClientView(FakePage(), self.business)
        view.customers = [guardado]
        view._refresh_customers()

        view._select_customer(guardado)

        self.assertEqual(view.selected_customer, guardado)
        self.assertEqual(view.nombre.value, "Ana Perez")
        self.assertEqual(view.telefono.value, "6141234567")
        self.assertEqual(view.direccion.value, "Calle 1")
        self.assertEqual(view.notas.value, "Renta de mesas")

    def test_tapping_selected_customer_again_deselects_it(self):
        guardado = Customer(name="Ana Perez", phone="6141234567")
        view = ClientView(FakePage(), self.business)
        view.customers = [guardado]

        view._select_customer(guardado)
        view.telefono.value = "6149999999"
        view._select_customer(guardado)

        self.assertIsNone(view.selected_customer)
        # Los campos se conservan al deseleccionar
        self.assertEqual(view.telefono.value, "6149999999")

    def test_selecting_another_customer_replaces_the_selection(self):
        ana = Customer(name="Ana Perez", phone="6141234567")
        luis = Customer(name="Luis Carrillo", phone="6145555555")
        view = ClientView(FakePage(), self.business)
        view.customers = [ana, luis]

        view._select_customer(ana)
        view._select_customer(luis)

        self.assertEqual(view.selected_customer, luis)
        self.assertEqual(view.nombre.value, "Luis Carrillo")
        self.assertEqual(view.telefono.value, "6145555555")


if __name__ == "__main__":
    unittest.main()
