import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from models.customer import Customer
from views.client_view import apply_customer_fallback


class CustomerFallbackTest(unittest.TestCase):
    def setUp(self):
        self.guardado = Customer(
            name="Ana Perez",
            phone="6141234567",
            address="Calle 1, Centro",
            notes="Renta de mesas",
        )

    def test_without_selected_customer_values_stay_unchanged(self):
        valores = {
            "full_name": "Luis",
            "phone": "6149999999",
            "address": "",
            "notes": "",
        }
        resultado = apply_customer_fallback(valores, None)

        self.assertEqual(resultado["full_name"], "Luis")
        self.assertEqual(resultado["phone"], "6149999999")
        self.assertEqual(resultado["address"], "")
        self.assertEqual(resultado["notes"], "")

    def test_empty_fields_are_filled_from_selected_customer(self):
        valores = {"full_name": "", "phone": "", "address": "", "notes": ""}
        resultado = apply_customer_fallback(valores, self.guardado)

        self.assertEqual(resultado["full_name"], "Ana Perez")
        self.assertEqual(resultado["phone"], "6141234567")
        self.assertEqual(resultado["address"], "Calle 1, Centro")
        self.assertEqual(resultado["notes"], "Renta de mesas")

    def test_filled_fields_are_not_overwritten_by_saved_customer(self):
        # Teléfono y dirección de entrega distintos solo para este ticket
        valores = {
            "full_name": "Ana Perez",
            "phone": "6149999999",
            "address": "Av. Entrega 22",
            "notes": "",
        }
        resultado = apply_customer_fallback(valores, self.guardado)

        self.assertEqual(resultado["phone"], "6149999999")
        self.assertEqual(resultado["address"], "Av. Entrega 22")
        # El nombre y las notas vacías sí se completan
        self.assertEqual(resultado["full_name"], "Ana Perez")
        self.assertEqual(resultado["notes"], "Renta de mesas")

    def test_partial_form_uses_only_missing_customer_data(self):
        valores = {
            "full_name": "Ana Perez",
            "phone": "",
            "address": "Av. Entrega 22",
            "notes": "",
        }
        resultado = apply_customer_fallback(valores, self.guardado)

        self.assertEqual(resultado["phone"], "6141234567")
        self.assertEqual(resultado["address"], "Av. Entrega 22")
        self.assertEqual(resultado["notes"], "Renta de mesas")

    def test_whitespace_only_fields_are_treated_as_empty(self):
        valores = {"full_name": "Ana Perez", "phone": "   ", "address": "", "notes": ""}
        resultado = apply_customer_fallback(valores, self.guardado)

        self.assertEqual(resultado["phone"], "6141234567")

    def test_customer_without_data_does_not_fill_anything(self):
        solo_nombre = Customer(name="Ana Perez")
        valores = {"full_name": "", "phone": "", "address": "", "notes": ""}
        resultado = apply_customer_fallback(valores, solo_nombre)

        self.assertEqual(resultado["full_name"], "Ana Perez")
        self.assertEqual(resultado["phone"], "")
        self.assertEqual(resultado["address"], "")
        self.assertEqual(resultado["notes"], "")


if __name__ == "__main__":
    unittest.main()
