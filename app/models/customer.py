from dataclasses import dataclass


@dataclass
class Customer:
	name: str
	phone: str = ""
	address: str = ""
	notes: str = ""
