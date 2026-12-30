import flet as ft
from datetime import datetime

import theme
from models.business import Business
from views.ticket_view import TicketView


class ClientView:
    def __init__(self, page: ft.Page, business: Business):
        self.page = page
        self.business = business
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
        nombre = theme.text_field(
            hint_text="Nombre del cliente",
            autofocus=True,
        )
        telefono = theme.text_field(
            hint_text="Ej. 6141234567",
            keyboard_type=ft.KeyboardType.PHONE,
            on_change=lambda e: limpiar_telefono(e),
        )
        direccion = theme.text_field(
            hint_text="Dirección del evento o domicilio",
            multiline=True,
            min_lines=2,
            max_lines=3,
        )
        notas = theme.text_field(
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
            campos = [nombre, telefono, direccion]
            if any(not (campo.value or "").strip() for campo in campos):
                mensaje.value = "Completa el nombre, teléfono y dirección del cliente."
                self.page.update()
                return

            telefono_valor = (telefono.value or "").strip()
            if len(telefono_valor) != 10 or not telefono_valor.isdigit():
                mensaje.value = "El teléfono debe tener exactamente 10 dígitos."
                self.page.update()
                return

            TicketView(
                self.page,
                self.business,
                {
                    "full_name": nombre.value.strip(),
                    "phone": telefono.value.strip(),
                    "address": direccion.value.strip(),
                    "notes": notas.value.strip(),
                },
            )

        boton_continuar = theme.primary_button(
            "Agregar conceptos",
            icon=ft.Icons.SAVE,
            on_click=continuar,
            height=52,
            expand=True,
        )
        boton_regresar = theme.back_button(on_click=self._regresar)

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
                    campo_con_etiqueta("Nombre completo", nombre, requerido=True),
                    campo_con_etiqueta("Teléfono", telefono),
                    campo_con_etiqueta("Dirección / Colonia", direccion),
                    campo_con_etiqueta("Notas adicionales", notas),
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

        contenido = ft.Column(
            controls=[
                boton_regresar,
                negocio,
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
                bgcolor=theme.BG_PAGE,
            )
        )
        self.page.bgcolor = theme.BG_PAGE
        self.page.update()

    def _regresar(self, e):
        from views.home_view import HomeView
        HomeView(self.page)
