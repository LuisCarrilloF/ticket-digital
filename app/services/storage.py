import json
import os
from pathlib import Path

from models.business import Business
from models.customer import Customer


BUNDLED_DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "businesses.json"
APP_DATA_DIR = Path(os.environ.get("FLET_APP_STORAGE_DATA", Path.home()))
DATA_FILE = APP_DATA_DIR / ".ticket_digital" / "businesses.json"

BUNDLED_CUSTOMERS_FILE = Path(__file__).resolve().parent.parent / "data" / "customers.json"
CUSTOMERS_FILE = APP_DATA_DIR / ".ticket_digital" / "customers.json"


def load_businesses():
	data_file = DATA_FILE if DATA_FILE.exists() else BUNDLED_DATA_FILE
	if not data_file.exists():
		return []

	try:
		data = json.loads(data_file.read_text(encoding="utf-8"))
	except (OSError, json.JSONDecodeError):
		return []

	return [
		Business(
			name=item["name"],
			description=item.get("description", "Nuevo negocio"),
			logo=item["logo"],
			services=item.get("services", []),
		)
		for item in data
	]


def save_businesses(businesses):
	DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
	data = [
		{
			"name": business.name,
			"description": business.description,
			"logo": business.logo,
			"services": business.services,
		}
		for business in businesses
	]
	DATA_FILE.write_text(
		json.dumps(data, ensure_ascii=False, indent=2),
		encoding="utf-8",
	)


def clear_businesses():
	DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
	DATA_FILE.write_text("[]", encoding="utf-8")


def reset_businesses():
	if DATA_FILE.exists():
		DATA_FILE.unlink()
	if BUNDLED_DATA_FILE.exists():
		BUNDLED_DATA_FILE.write_text("[]", encoding="utf-8")


# ---------------------------------------------------------------------------
# CLIENTES
# ---------------------------------------------------------------------------

def normalize_customer_name(name: str) -> str:
	"""Normaliza el nombre para comparar clientes (espacios y mayúsculas)."""
	return " ".join((name or "").split()).casefold()


def load_customers():
	data_file = CUSTOMERS_FILE if CUSTOMERS_FILE.exists() else BUNDLED_CUSTOMERS_FILE
	if not data_file.exists():
		return []

	try:
		data = json.loads(data_file.read_text(encoding="utf-8"))
	except (OSError, json.JSONDecodeError):
		return []

	return [
		Customer(
			name=item["name"],
			phone=item.get("phone", ""),
			address=item.get("address", ""),
			notes=item.get("notes", ""),
		)
		for item in data
	]


def save_customers(customers):
	CUSTOMERS_FILE.parent.mkdir(parents=True, exist_ok=True)
	data = [
		{
			"name": customer.name,
			"phone": customer.phone,
			"address": customer.address,
			"notes": customer.notes,
		}
		for customer in customers
	]
	CUSTOMERS_FILE.write_text(
		json.dumps(data, ensure_ascii=False, indent=2),
		encoding="utf-8",
	)


def upsert_customer(customers, customer):
	"""Agrega un cliente nuevo o completa el registro existente.

	Regla: solo se rellenan los campos vacíos del registro guardado.
	Nunca se sobrescriben datos ya existentes, para que el teléfono o la
	dirección de entrega de un ticket puntual no pisen los datos del cliente.

	Modifica `customers` en su lugar y devuelve el registro guardado.
	"""
	existing = next(
		(
			saved for saved in customers
			if normalize_customer_name(saved.name) == normalize_customer_name(customer.name)
		),
		None,
	)

	if existing is None:
		customers.append(customer)
		return customer

	if not existing.phone.strip() and customer.phone.strip():
		existing.phone = customer.phone.strip()
	if not existing.address.strip() and customer.address.strip():
		existing.address = customer.address.strip()
	if not existing.notes.strip() and customer.notes.strip():
		existing.notes = customer.notes.strip()

	return existing
