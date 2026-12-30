import flet as ft
from datetime import datetime, timedelta

import theme
from models.business import Business
from models.customer import Customer
from services.storage import (
    load_customers,
    normalize_customer_name,
    save_customers,
    upsert_customer,
)
from services.ticket_generator import format_delivery_date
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
        self.delivery_date = None
        self._build()

    def _build(self):
        titulo = ft.Text(
            "Información del Cliente",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT,
        )
        negocio = ft.Text(
            f"Ticket para {self.business.name}",
            size=13,
            color=theme.TEXT_MUTED,
        )
        self.nombre = theme.text_field(
            hint_text="Nombre del cliente",
            autofocus=True,
            keyboard_type=ft.KeyboardType.NAME,
        )
        self.telefono = theme.text_field(
            hint_text="Ej. 6141234567",
            keyboard_type=ft.KeyboardType.PHONE,
            on_change=lambda e: limpiar_telefono(e),
        )
        self.direccion = theme.text_field(
            hint_text="Dirección del evento o domicilio",
            multiline=True,
            min_lines=2,
            max_lines=3,
        )
        self.notas = theme.text_field(
            hint_text="Detalles del servicio, observaciones...",
            multiline=True,
            min_lines=3,
            max_lines=4,
        )
        mensaje = theme.message()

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
                    "delivery_date": (
                        self.delivery_date.isoformat() if self.delivery_date else ""
                    ),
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

        boton_continuar = theme.primary_button(
            "Agregar conceptos",
            icon=ft.Icons.SAVE,
            on_click=continuar,
            height=52,
            expand=True,
        )
        boton_regresar = theme.back_button(on_click=self._regresar)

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
                    color=theme.TEXT_MUTED,
                ),
                ft.Text(
                    "Toca un cliente para usar sus datos; tócalo otra vez para "
                    "deseleccionarlo. Lo que dejes vacío se completa con lo guardado.",
                    size=12,
                    color=theme.TEXT_SECONDARY,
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
            return ft.Column(
                controls=[
                    theme.field_label(etiqueta, required=requerido),
                    campo,
                ],
                spacing=6,
            )

        informacion = theme.card(
            ft.Column(
                controls=[
                    titulo,
                    campo_con_etiqueta("Nombre completo", self.nombre, requerido=True),
                    campo_con_etiqueta("Teléfono", self.telefono),
                    campo_con_etiqueta("Dirección / Colonia", self.direccion),
                    campo_con_etiqueta("Notas adicionales", self.notas),
                ],
                spacing=12,
            ),
            padding=20,
        )

        informacion_fecha = theme.card(
            ft.Row(
                controls=[
                    theme.icon_badge(
                        ft.Icons.CALENDAR_MONTH,
                        box=42,
                        radius=21,
                        icon_size=20,
                        color=theme.NAVY,
                        bg=theme.GOLD_SOFT,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "FECHA DEL TICKET",
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color=theme.TEXT_MUTED,
                            ),
                            ft.Text(
                                fecha_texto,
                                size=13,
                                color=theme.TEXT,
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=16,
        )

        # --------------------------------
        # FECHA DE ENTREGA (OPCIONAL)
        # --------------------------------

        self.entrega_valor = ft.Text(
            "Toca para elegir",
            size=13,
            color=theme.TEXT_MUTED,
        )

        hoy = datetime.now()
        self.date_picker = ft.DatePicker(
            first_date=hoy,
            last_date=hoy + timedelta(days=730),
            help_text="Fecha de entrega del ticket",
            confirm_text="Aceptar",
            cancel_text="Cancelar",
            on_change=self._on_fecha_entrega,
        )

        informacion_entrega = theme.card(
            ft.Row(
                controls=[
                    theme.icon_badge(
                        ft.Icons.EVENT,
                        box=42,
                        radius=21,
                        icon_size=20,
                        color=theme.NAVY,
                        bg=theme.NAVY_MIST,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "FECHA DE ENTREGA (OPCIONAL)",
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color=theme.TEXT_MUTED,
                            ),
                            self.entrega_valor,
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Icon(
                        ft.Icons.CHEVRON_RIGHT,
                        size=26,
                        color=theme.TEXT_MUTED,
                    ),
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=16,
            on_click=self._abrir_fecha_entrega,
        )

        contenido = ft.Column(
            controls=[
                boton_regresar,
                negocio,
                clientes_guardados,
                informacion,
                informacion_fecha,
                informacion_entrega,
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
                bgcolor=theme.BG_PAGE,
            )
        )
        self.page.bgcolor = theme.BG_PAGE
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
                            color=theme.TEXT_MUTED,
                        ),
                        ft.Text(
                            "Aún no hay clientes guardados. El primero que uses "
                            "en un ticket quedará guardado aquí.",
                            size=13,
                            color=theme.TEXT_MUTED,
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
                        color=theme.NAVY if seleccionado else theme.TEXT_MUTED,
                    ),
                    width=44,
                    height=44,
                    bgcolor=theme.NAVY_TINT if seleccionado else theme.SURFACE_ALT,
                    border_radius=22,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    controls=[
                        ft.Text(
                            customer.name,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                            color=theme.TEXT,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            resumen,
                            size=12,
                            color=theme.TEXT_SECONDARY,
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
                    color=theme.SUCCESS if seleccionado else theme.TEXT_MUTED,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        return ft.Container(
            content=fila,
            padding=12,
            bgcolor=theme.NAVY_MIST if seleccionado else theme.SURFACE,
            border_radius=14,
            border=ft.Border.all(1, theme.NAVY if seleccionado else theme.BORDER),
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

    def _abrir_fecha_entrega(self, e):
        if self.date_picker.open:
            return
        self.page.show_dialog(self.date_picker)

    def _on_fecha_entrega(self, e):
        valor = e.control.value
        if valor is None:
            self.page.pop_dialog()
            return

        # El picker puede devolver datetime o date; se guarda como date
        fecha = valor.date() if isinstance(valor, datetime) else valor
        self.delivery_date = fecha
        self.entrega_valor.value = format_delivery_date(fecha.isoformat())
        self.entrega_valor.color = theme.TEXT
        self.page.pop_dialog()
        self.page.update()

    def _regresar(self, e):
        from views.home_view import HomeView
        HomeView(self.page)
