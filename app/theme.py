"""Estilos de Ticket Digital: paleta y fábricas de controles.

Aquí vive toda la estética de la aplicación (colores, tipografía de apoyo y
controles reutilizables). Las vistas solo componen layout y lógica y
referencian estos valores: para cambiar el aspecto basta con editar este
archivo.

Paleta base: el azul oscuro del negocio (#000D55) como color principal,
un acento dorado complementario para resaltar montos y destacados, y
neutros fríos que armonizan con el azul.
"""

import flet as ft

# ============================================================
# AZUL DE MARCA (base del negocio)
# ============================================================
NAVY = "#000D55"          # color principal
NAVY_DEEP = "#00072E"     # degradados y sombras
NAVY_SOFT = "#0A1C66"     # superficies sobre azul
NAVY_MID = "#1E3EA8"      # acento secundario
NAVY_TINT = "#DCE4F7"     # fondo azulado suave
NAVY_MIST = "#EEF2FC"     # fondo muy suave (selección)

# ============================================================
# ACENTO DORADO (complementario del azul)
# ============================================================
GOLD = "#E8A317"
GOLD_DEEP = "#C97A00"
GOLD_SOFT = "#FFF1D6"     # totales, notas y avisos
GOLD_PALE = "#FFF8EC"

# ============================================================
# NEUTROS FRÍOS
# ============================================================
BG_PAGE = "#F1F4FB"       # fondo general de las vistas
SURFACE = "#FFFFFF"       # tarjetas y campos
SURFACE_ALT = "#F7F9FE"   # secciones internas
BORDER = "#DDE3F0"        # bordes de tarjeta
BORDER_INPUT = "#CFD8EC"  # bordes de campo
TEXT = "#0B1226"          # texto principal
TEXT_SECONDARY = "#5A6480"# texto secundario
TEXT_MUTED = "#8B93AB"    # etiquetas y ayudas
ON_NAVY = "#FFFFFF"       # texto sobre azul
ON_NAVY_MUTED = "#C3CEEC" # texto secundario sobre azul
SHADOW = "#18000000"      # sombra de tarjeta
SHADOW_HERO = "#2600072E" # sombra del encabezado con degradado

# ============================================================
# SEMÁNTICOS
# ============================================================
SUCCESS = "#1B7A3E"
ERROR = "#C62828"
WARNING = "#B26A00"


# ============================================================
# DEGRADADOS
# ============================================================

def hero_gradient() -> ft.LinearGradient:
    """Degradado diagonal usado en encabezados destacados."""
    return ft.LinearGradient(
        begin=ft.Alignment.TOP_LEFT,
        end=ft.Alignment.BOTTOM_RIGHT,
        colors=[NAVY, NAVY_MID],
    )


# ============================================================
# FÁBRICAS DE CONTROLES
# ============================================================

def text_field(**kwargs) -> ft.TextField:
    """TextField con el estilo por defecto de la app.

    Cualquier propiedad se puede sobrescribir desde la vista.
    """
    style = dict(
        color=TEXT,
        bgcolor=SURFACE,
        border_color=BORDER_INPUT,
        border_radius=12,
        focused_border_color=NAVY,
        focused_border_width=2,
        cursor_color=NAVY,
        content_padding=ft.Padding(left=14, right=14, top=14, bottom=14),
        label_style=ft.TextStyle(
            size=12,
            weight=ft.FontWeight.BOLD,
            color=TEXT_MUTED,
        ),
        hint_style=ft.TextStyle(color=TEXT_MUTED),
    )
    style.update(kwargs)
    return ft.TextField(**style)


def card(
    content,
    *,
    padding=16,
    radius=16,
    selected=False,
    on_click=None,
    **kwargs,
) -> ft.Container:
    """Tarjeta blanca con borde suave; `selected` la resalta en azul."""
    return ft.Container(
        content=content,
        bgcolor=NAVY_MIST if selected else SURFACE,
        border=ft.Border.all(2 if selected else 1, NAVY if selected else BORDER),
        border_radius=radius,
        padding=padding,
        on_click=on_click,
        **kwargs,
    )


def highlight_box(content, *, padding=12, radius=0, **kwargs) -> ft.Container:
    """Caja dorada para totales, notas y avisos de importe."""
    return ft.Container(
        content=content,
        bgcolor=GOLD_SOFT,
        padding=padding,
        border_radius=radius,
        **kwargs,
    )


def _label(content, *, bold=True):
    if isinstance(content, ft.Control):
        return content
    return ft.Text(
        str(content),
        weight=ft.FontWeight.BOLD if bold else None,
    )


def primary_button(
    content,
    *,
    on_click=None,
    icon=None,
    height=48,
    expand=False,
    **kwargs,
) -> ft.ElevatedButton:
    """Botón principal en azul de marca."""
    return ft.ElevatedButton(
        content=_label(content),
        icon=icon,
        on_click=on_click,
        bgcolor=NAVY,
        color=ON_NAVY,
        height=height,
        expand=expand,
        **kwargs,
    )


def secondary_button(
    content,
    *,
    on_click=None,
    icon=None,
    height=48,
    expand=False,
    **kwargs,
) -> ft.OutlinedButton:
    """Botón de contorno en azul sobre tarjeta blanca."""
    return ft.OutlinedButton(
        content=_label(content),
        icon=icon,
        on_click=on_click,
        style=ft.ButtonStyle(
            color=NAVY,
            side=ft.BorderSide(1, NAVY),
            bgcolor=SURFACE,
        ),
        height=height,
        expand=expand,
        **kwargs,
    )


def danger_button(
    content,
    *,
    on_click=None,
    icon=None,
    height=48,
    expand=False,
    **kwargs,
) -> ft.OutlinedButton:
    """Botón de contorno en rojo (cancelar, eliminar)."""
    return ft.OutlinedButton(
        content=_label(content),
        icon=icon,
        on_click=on_click,
        style=ft.ButtonStyle(
            color=ERROR,
            side=ft.BorderSide(1, ERROR),
            bgcolor=SURFACE,
        ),
        height=height,
        expand=expand,
        **kwargs,
    )


def back_button(*, on_click, label="Regresar") -> ft.TextButton:
    """Botón de navegación atrás."""
    return ft.TextButton(
        content=ft.Text(label, color=TEXT_SECONDARY),
        icon=ft.Icons.ARROW_BACK,
        on_click=on_click,
        style=ft.ButtonStyle(color=TEXT_SECONDARY),
    )


def section_label(text: str) -> ft.Text:
    """Etiqueta de sección en mayúsculas y gris apagado."""
    return ft.Text(
        text.upper(),
        size=12,
        weight=ft.FontWeight.BOLD,
        color=TEXT_MUTED,
    )


def field_label(text: str, *, required: bool = False):
    """Etiqueta de campo de formulario; marca con `*` los obligatorios."""
    label = section_label(text)
    if not required:
        return label
    return ft.Row(
        controls=[
            label,
            ft.Text("*", color=ERROR, size=12, weight=ft.FontWeight.BOLD),
        ],
        spacing=2,
    )


def hint(text: str, *, size=12) -> ft.Text:
    """Texto auxiliar pequeño en gris apagado."""
    return ft.Text(text, size=size, color=TEXT_MUTED)


def message(text: str = "") -> ft.Text:
    """Texto de aviso/error del formulario."""
    return ft.Text(text, color=ERROR)


def pill(
    text,
    *,
    bg=GOLD_SOFT,
    color=NAVY,
    size=12,
    padding=ft.Padding(left=10, right=10, top=4, bottom=4),
) -> ft.Container:
    """Chipa redondeada para contadores y etiquetas."""
    return ft.Container(
        content=ft.Text(str(text), size=size, weight=ft.FontWeight.BOLD, color=color),
        bgcolor=bg,
        border_radius=20,
        padding=padding,
    )


def icon_badge(
    icon,
    *,
    box=44,
    radius=22,
    icon_size=22,
    color=NAVY,
    bg=NAVY_TINT,
) -> ft.Container:
    """Icono circular usado como avatar o indicador."""
    return ft.Container(
        content=ft.Icon(icon, size=icon_size, color=color),
        width=box,
        height=box,
        bgcolor=bg,
        border_radius=radius,
        alignment=ft.Alignment.CENTER,
    )


def screen(content, *, padding=12, **kwargs) -> ft.Container:
    """Lienzo de vista con el fondo general."""
    return ft.Container(
        content=content,
        expand=True,
        padding=padding,
        bgcolor=BG_PAGE,
        **kwargs,
    )


def apply_theme(page: ft.Page):
    """Aplica la base visual global de la página (semilla de color)."""
    page.bgcolor = BG_PAGE
    page.theme = ft.Theme(color_scheme_seed=NAVY)
    page.theme_mode = ft.ThemeMode.LIGHT
