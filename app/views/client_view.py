import flet as ft
from datetime import datetime

from models.business import Business
from models.customer import Customer
from services.storage import (
    load_customers,
    normalize_customer_name,
    save_customers,
    upsert_customer,
)
from views.ticket_view import TicketView


def apply_customer_fallback(values: dict, customer) -> dict:
    """Completa con los datos guardados los campos que lleguen vacíos.

    `values` usa las claves del ticket: full_name, phone, address, notes.
    Si no hay cliente seleccionado, devuelve `values` sin cambios.
    """
    if customer is None:
        return values

    completado = dict(values)
    if not (completado.get("full_name") or "").strip():
        completado["full_name"] = customer.name.strip()
    if not (completado.get("phone") or "").strip():
        completado["phone"] = customer.phone.strip()
    if not (completado.get("address") or "").strip():
        completado["address"] = customer.address.strip()
    if not (completado.get("notes") or "").strip():
        completado["notes"] = customer.notes.strip()
    return completado


class ClientView:
    def __init__(self, page: ft.Page, business: Business):
        self.page = page
        self.business = business
        self.customers = load_customers()
        self.selected_customer = None
        self._build()

    def _build(self):
        titulo = ft.Text(
            "Información del Cliente",
            size=16,
            weight=ft.FontWeight.BOLD,
            color="#000000",
        )
        negocio = ft.Text(
            f"Ticket para {self.business.name}",
            size=13,
            color="#817A73",
        )
        self.nombre = ft.TextField(
            hint_text="Nombre del cliente",
            autofocus=True,
            keyboard_type=ft.KeyboardType.NAME,
            color="#000000",
            bgcolor="#FFFFFF",
            border_color="#DED8D1",
            border_radius=12,
            content_padding=ft.Padding(left=14, right=14, top=14, bottom=14),
        )
        self.telefono = ft.TextField(
            hint_text="Ej. 6141234567",
            keyboard_type=ft.KeyboardType.PHONE,
            on_change=lambda e: limpiar_telefono(e),
            color="#000000",
            bgcolor="#FFFFFF",
            border_color="#DED8D1",
            border_radius=12,
            content_padding=ft.Padding(left=14, right=14, top=14, bottom=14),
        )
        self.direccion = ft.TextField(
            hint_text="Dirección del evento o domicilio",
            multiline=True,
            min_lines=2,
            max_lines=3,
            color="#000000",
            bgcolor="#FFFFFF",
            border_color="#DED8D1",
            border_radius=12,
            content_padding=ft.Padding(left=14, right=14, top=14, bottom=14),
        )
        self.notas = ft.TextField(
            hint_text="Detalles del servicio, observaciones...",
            multiline=True,
            min_lines=3,
            max_lines=4,
            color="#000000",
            bgcolor="#FFFFFF",
            border_color="#DED8D1",
            border_radius=12,
            content_padding=ft.Padding(left=14, right=14, top=14, bottom=14),
        )
        mensaje = ft.Text(color="#B3261E")

        def limpiar_telefono(e):
            valor = "".join(
                caracter for caracter in (e.control.value or "") if caracter.isdigit()
            )[:10]
            if e.control.value != valor:
                e.control.value = valor
                e.control.update()

        def continuar(e):
            # --------------------------------
            # DATOS DEL TICKET
            # --------------------------------
            datos = apply_customer_fallback(
                {
                    "full_name": (self.nombre.value or "").strip(),
                    "phone": (self.telefono.value or "").strip(),
                    "address": (self.direccion.value or "").strip(),
                    "notes": (self.notas.value or "").strip(),
                },
                self.selected_customer,
            )

            # Se reflejan en el formulario para que se vea qué datos se usan
            self.nombre.value = datos["full_name"]
            self.telefono.value = datos["phone"]
            self.direccion.value = datos["address"]
            self.notas.value = datos["notes"]

            campos = [datos["full_name"], datos["phone"], datos["address"]]
            if any(not valor for valor in campos):
                mensaje.value = "Completa el nombre, teléfono y dirección del cliente."
                self.page.update()
                return

            if len(datos["phone"]) != 10 or not datos["phone"].isdigit():
                mensaje.value = "El teléfono debe tener exactamente 10 dígitos."
                self.page.update()
                return

            # --------------------------------
            # GUARDAR CLIENTE (SOLO COMPLETA CAMPOS VACÍOS)
            # --------------------------------
            cliente = Customer(
                name=datos["full_name"],
                phone=datos["phone"],
                address=datos["address"],
                notes=datos["notes"],
            )
            self.selected_customer = upsert_customer(self.customers, cliente)
            save_customers(self.customers)

            TicketView(
                self.page,
                self.business,
                datos,
            )

        boton_continuar = ft.ElevatedButton(
            content=ft.Text("Agregar conceptos", weight=ft.FontWeight.BOLD),
            icon=ft.Icons.SAVE,
            on_click=continuar,
            bgcolor="#000D55",
            color="#F2F3F8",
            height=52,
            expand=True,
        )
        boton_regresar = ft.TextButton(
            content=ft.Text("Regresar", color="#000000"),
            icon=ft.Icons.ARROW_BACK,
            on_click=self._regresar,
            style=ft.ButtonStyle(color="#000000"),
        )

        # --------------------------------
        # CLIENTES GUARDADOS
        # --------------------------------

        self.seccion_clientes = ft.Column(controls=[], spacing=8)
        self._refresh_customers()

        clientes_guardados = ft.Column(
            controls=[
                ft.Text(
                    "CLIENTES GUARDADOS",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color="#817A73",
                ),
                ft.Text(
                    "Toca un cliente para usar sus datos; tócalo otra vez para "
                    "deseleccionarlo. Lo que dejes vacío se completa con lo guardado.",
                    size=12,
                    color="#777777",
                ),
                self.seccion_clientes,
            ],
            spacing=6,
        )

        fecha = datetime.now()
        dias = [
            "lunes", "martes", "miércoles", "jueves",
            "viernes", "sábado", "domingo",
        ]
        meses = [
            "enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
        ]
        fecha_texto = f"{dias[fecha.weekday()]}, {fecha.day} de {meses[fecha.month - 1]} de {fecha.year}"

        def campo_con_etiqueta(etiqueta, campo, requerido=False):
            texto = ft.Text(
                etiqueta.upper(),
                size=12,
                weight=ft.FontWeight.BOLD,
                color="#817A73",
            )
            if requerido:
                texto = ft.Row(
                    controls=[
                        texto,
                        ft.Text("*", color="#B3261E", size=12, weight=ft.FontWeight.BOLD),
                    ],
                    spacing=2,
                )
            return ft.Column(controls=[texto, campo], spacing=6)

        informacion = ft.Container(
            content=ft.Column(
                controls=[
                    titulo,
                    campo_con_etiqueta("Nombre completo", self.nombre, requerido=True),
                    campo_con_etiqueta("Teléfono", self.telefono),
                    campo_con_etiqueta("Dirección / Colonia", self.direccion),
                    campo_con_etiqueta("Notas adicionales", self.notas),
                ],
                spacing=12,
            ),
            bgcolor="#FFFFFF",
            border_radius=16,
            padding=20,
            border=ft.Border.all(1, "#E1DDD7"),
        )

        informacion_fecha = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.CALENDAR_MONTH,
                            color="#4B83C5",
                            size=20,
                        ),
                        bgcolor="#FFF0B8",
                        border_radius=30,
                        padding=10,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "FECHA DEL TICKET",
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color="#817A73",
                            ),
                            ft.Text(
                                fecha_texto,
                                size=13,
                                color="#000000",
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                ],
                spacing=12,
            ),
            bgcolor="#FFFFFF",
            border_radius=16,
            padding=16,
            border=ft.Border.all(1, "#E1DDD7"),
        )

        contenido = ft.Column(
            controls=[
                boton_regresar,
                negocio,
                clientes_guardados,
                informacion,
                informacion_fecha,
                mensaje,
            ],
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        self.page.controls.clear()
        self.page.add(
            ft.Container(
                content=ft.Column(
                    controls=[
                        contenido,
                        ft.Container(
                            content=boton_continuar,
                            padding=ft.Padding(top=10, bottom=4),
                        ),
                    ],
                    expand=True,
                    spacing=0,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                expand=True,
                padding=12,
                bgcolor="#F7F5F0",
            )
        )
        self.page.bgcolor = "#F7F5F0"
        self.page.update()

    # ============================================================
    # CLIENTES GUARDADOS
    # ============================================================

    def _refresh_customers(self):
        self.seccion_clientes.controls.clear()

        if not self.customers:
            self.seccion_clientes.controls.append(
                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.PERSON_OUTLINE,
                            size=20,
                            color="#817A73",
                        ),
                        ft.Text(
                            "Aún no hay clientes guardados. El primero que uses "
                            "en un ticket quedará guardado aquí.",
                            size=13,
                            color="#817A73",
                        ),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )
            )
            return

        for customer in self.customers:
            self.seccion_clientes.controls.append(
                self._create_customer_row(customer)
            )

    def _create_customer_row(self, customer: Customer):
        seleccionado = (
            self.selected_customer is not None
            and normalize_customer_name(self.selected_customer.name)
            == normalize_customer_name(customer.name)
        )

        resumen = " · ".join(
            parte for parte in (customer.phone, customer.address) if parte
        ) or "Sin teléfono ni dirección"

        fila = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Icon(
                        ft.Icons.PERSON,
                        size=22,
                        color="#000D55" if seleccionado else "#848282",
                    ),
                    width=44,
                    height=44,
                    bgcolor="#E8EDF7" if seleccionado else "#F5F3ED",
                    border_radius=22,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    controls=[
                        ft.Text(
                            customer.name,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                            color="#000000",
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            resumen,
                            size=12,
                            color="#777777",
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Icon(
                    ft.Icons.CHECK_CIRCLE if seleccionado else ft.Icons.CHEVRON_RIGHT,
                    size=24 if seleccionado else 26,
                    color="#2E7D32" if seleccionado else "#AAAAAA",
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        return ft.Container(
            content=fila,
            padding=12,
            bgcolor="#F2F6FD" if seleccionado else "#FFFFFF",
            border_radius=14,
            border=ft.Border.all(1, "#000D55" if seleccionado else "#E1DDD7"),
            on_click=lambda e, c=customer: self._select_customer(c),
        )

    def _select_customer(self, customer: Customer):
        mismo_cliente = (
            self.selected_customer is not None
            and normalize_customer_name(self.selected_customer.name)
            == normalize_customer_name(customer.name)
        )

        if mismo_cliente:
            # Segunda vez que se toca: se quita la selección (los campos se quedan)
            self.selected_customer = None
        else:
            self.selected_customer = customer
            self.nombre.value = customer.name
            self.telefono.value = customer.phone
            self.direccion.value = customer.address
            self.notas.value = customer.notes

        self._refresh_customers()
        self.page.update()

    def _regresar(self, e):
        from views.home_view import HomeView
        HomeView(self.page)
