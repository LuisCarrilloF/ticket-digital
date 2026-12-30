# context.md — Estado vivo del proyecto

> **Archivo de contexto de Ticket Digital.**  
> Sincronizado con [`AGENTS.md`](AGENTS.md): toda modificación del código **debe** reflejarse aquí
> en la misma respuesta (ver sección 8 de `AGENTS.md` → *Regla principal: sincronizar `context.md`*).  
> Este documento es **solo lectura para agentes** salvo para actualizarlo según esa regla.

- **Última actualización:** 2026-12-30
- **Versión del documento:** 1.0

---

## 1. Resumen

Aplicación de escritorio (Python 3.13+ / Flet 0.86.5) para gestionar negocios, clientes y
conceptos de compra, y generar tickets en **texto**, **SVG** y **PNG**. Persistencia local en JSON.

Documentación de uso, instalación y compilación APK: [`README.md`](README.md).

---

## 2. Estructura actual del proyecto

```text
ticket-digital/
├── AGENTS.md                  # reglas para agentes (este repo) — ESTABLE
├── context.md                 # estado vivo del proyecto — se actualiza con cada cambio
├── main.py                    # punto de entrada: arranca Flet con assets_dir=app/assets
├── README.md                  # documentación general
├── requirements.txt           # dependencias fijadas (pin exacto)
├── .gitignore
├── app/
│   ├── main.py                # configura la página (700px ancho) y lanza HomeView
│   ├── theme.py               # paleta de colores y fábricas de controles (estilos)
│   ├── assets/                # logos, fuentes y recursos visuales (ignorado por git)
│   ├── data/                  # businesses.json empaquetado como fallback (puede no existir)
│   ├── models/
│   │   ├── business.py        # Business
│   │   ├── customer.py        # Customer (name, phone, address, notes)
│   │   └── ticket.py          # TicketItem, Ticket (dataclasses, Decimal)
│   ├── services/
│   │   ├── storage.py         # load/save/clear/reset businesses y customers (JSON)
│   │   ├── ticket_generator.py# generate_ticket (texto), _svg, _png, format_amount
│   │   └── image_loader.py    # image_source(logo)
│   └── views/
│       ├── home_view.py       # HomeView: lista y selecciona negocios
│       ├── add_negocio_view.py# AddNegocioView: alta de negocio
│       ├── client_view.py     # ClientView: clientes guardados + datos del cliente
│       └── ticket_view.py     # TicketView: conceptos + generación/compartir comprobante
└── tests/
    ├── test_ticket_generator.py  # TicketGeneratorTest
    ├── test_storage.py           # ClearBusinessesTest
    ├── test_customers_storage.py # CustomersStorageTest (alta y respaldo de clientes)
    ├── test_customer_fallback.py # CustomerFallbackTest (campos vacíos ← cliente)
    └── test_client_view_build.py # ClientViewBuildTest (construcción de la vista)
```

> **Nota:** no existen `app/assets/` ni `app/data/businesses.json` (ni `customers.json`) en el
> repo en este momento; `storage.py` los tolera (devuelve `[]` si no hay fichero).

---

## 3. Mapa del código

### Modelos (`app/models/`) — sin dependencia de Flet

| Símbolo | Archivo | Descripción |
|---|---|---|
| `Business` | `business.py` | `name`, `description`, `logo`, `services: list[str]` |
| `Customer` | `customer.py` | `name`, `phone`, `address`, `notes` (con valores por defecto `""`) |
| `TicketItem` | `ticket.py` | `concept`, `quantity`, `unit_price: Decimal`; prop. `subtotal` |
| `Ticket` | `ticket.py` | `business_name`, `customer: dict`, `items`, `business_logo`, `business_description`; prop. `total` |

### Servicios (`app/services/`)

| Función | Archivo | Descripción |
|---|---|---|
| `load_businesses()` | `storage.py` | Lee `DATA_FILE` (o fallback `BUNDLED_DATA_FILE`) → `list[Business]` |
| `save_businesses(businesses)` | `storage.py` | Escribe JSON con `indent=2`, `ensure_ascii=False` |
| `clear_businesses()` / `reset_businesses()` | `storage.py` | Vacía / borra el fichero del usuario (+ fallback empaquetado) |
| `load_customers()` | `storage.py` | Lee `CUSTOMERS_FILE` (o fallback `BUNDLED_CUSTOMERS_FILE`) → `list[Customer]` |
| `save_customers(customers)` | `storage.py` | Escribe `customers.json` con el mismo formato que los negocios |
| `normalize_customer_name(name)` | `storage.py` | Normaliza nombre (espacios + mayúsculas) para comparar clientes |
| `upsert_customer(customers, customer)` | `storage.py` | Alta o completado de cliente: **solo rellena campos vacíos**, nunca sobrescribe; modifica la lista y devuelve el registro guardado |
| `format_amount(amount)` | `ticket_generator.py` | Formato monetario estándar del proyecto |
| `generate_ticket(ticket)` | `ticket_generator.py` | Ticket como texto |
| `generate_ticket_svg(ticket, ticket_number, date_text)` | `ticket_generator.py` | Ticket como SVG |
| `generate_ticket_png(ticket, ticket_number, date_text)` | `ticket_generator.py` | Ticket como PNG (`bytes`), usado por tests |
| `image_source(logo)` | `image_loader.py` | Resuelve la ruta/fuente de un logo para Flet |

**Rutas de datos** (`storage.py`):
- Usuario: `FLET_APP_STORAGE_DATA` (o `~`) → `.ticket_digital/businesses.json` y `.ticket_digital/customers.json` (en Windows, `%USERPROFILE%\.ticket_digital\`).
- Fallback empaquetado: `app/data/businesses.json` y `app/data/customers.json`.

### Estilos (`app/theme.py`)

Única fuente de colores y estilos de la UI. Las vistas **no** definen colores propios.

| Símbolo | Descripción |
|---|---|
| `NAVY`, `NAVY_DEEP`, `NAVY_SOFT`, `NAVY_MID`, `NAVY_TINT`, `NAVY_MIST` | Azul de marca `#000D55` y variantes |
| `GOLD`, `GOLD_DEEP`, `GOLD_SOFT`, `GOLD_PALE` | Acento dorado complementario |
| `BG_PAGE`, `SURFACE`, `SURFACE_ALT`, `BORDER`, `BORDER_INPUT` | Neutros fríos (fondos, tarjetas, bordes) |
| `TEXT`, `TEXT_SECONDARY`, `TEXT_MUTED`, `ON_NAVY`, `ON_NAVY_MUTED` | Texto sobre claro / sobre azul |
| `SHADOW`, `SHADOW_HERO` | Sombras de tarjeta y encabezado |
| `SUCCESS`, `ERROR`, `WARNING` | Colores semánticos |
| `hero_gradient()` | Degradado diagonal de encabezados |
| `text_field(**kw)` | TextField con estilo por defecto (fondo blanco, foco azul) |
| `card(content, ...)` | Tarjeta blanca con borde suave (`selected=True` la resalta) |
| `highlight_box(content, ...)` | Caja dorada para totales/notas/avisos |
| `primary_button` / `secondary_button` / `danger_button` | Botón azul / contorno azul / contorno rojo |
| `back_button(on_click)` | Botón de navegación "Regresar" |
| `section_label` / `field_label` / `hint` / `message` | Etiquetas y textos auxiliares de formularios |
| `pill(text, ...)` / `icon_badge(icon, ...)` | Chipa redondeada / icono circular |
| `screen(content, ...)` | Lienzo de vista con el fondo general |
| `apply_theme(page)` | Fondo global + `Theme(color_scheme_seed=NAVY)` |

> `app/services/ticket_generator.py` mantiene sus propios colores (están fijados por tests
> del SVG/PNG y no dependen de Flet).

### Vistas (`app/views/`) — Flet

Cada vista: clase con `__init__(...)` + `_build()` y handlers privados `_accion`.

| Clase | Archivo | Responsabilidad |
|---|---|---|
| `HomeView(page)` | `home_view.py` | Lista negocios, refresca (`_refresh_businesses`), tarjetas, borrar/limpiar |
| `AddNegocioView(page, on_saved)` | `add_negocio_view.py` | Formulario de negocio; callback `on_saved(business)` |
| `ClientView(page, business)` | `client_view.py` | Lista de clientes guardados (tarjetas tocables), datos del cliente, respaldo de campos y alta del cliente |
| `TicketView(page, business, customer)` | `ticket_view.py` | Conceptos (alta/baja/validación), genera el ticket y muestra/comparte el comprobante |

Función de módulo probable sin interfaz:

| Función | Archivo | Descripción |
|---|---|---|
| `apply_customer_fallback(values, customer)` | `client_view.py` | Completa con los datos guardados los campos vacíos del ticket (`full_name`, `phone`, `address`, `notes`); nunca pisa lo que ya está escrito |

### Navegación

```text
main() → HomeView
HomeView ──_agregar_negocio──▶ AddNegocioView ──on_saved──▶ HomeView
HomeView ──_select_business──▶ ClientView ──▶ TicketView ──▶ vista de comprobante
ClientView / TicketView ──_regresar──▶ HomeView
TicketView: "guardar" re-entra a TicketView (ver línea ~608 de ticket_view.py)
```

### Punto de entrada

- `main.py` (raíz): inserta `app/` en `sys.path`, importa `app.main.main`, llama
  `ft.run(main, assets_dir="app/assets")`.
- `app/main.py`: `page.title = "Ticket Digital"`, ventana 700px (mín. 360),
  `theme.apply_theme(page)` (fondo global + semilla de color `#000D55`), lanza `HomeView`.

---

## 4. Dependencias

Definidas en [`requirements.txt`](requirements.txt) (versiones fijadas). Directas:

| Paquete | Versión | Uso |
|---|---|---|
| `flet` | 0.86.5 | UI |
| `Pillow` | 12.2.0 | Generación PNG / fuentes |
| `qrcode` | 8.2 | QR en el ticket |

Resto del fichero son dependencias transitivas (httpx, rich, Jinja2, etc.).

---

## 5. Decisiones técnicas

| Decisión | Motivo |
|---|---|
| `Decimal` en `Ticket`/`TicketItem` | Evitar errores de punto flotante en dinero |
| Persistencia centralizada en `storage.py` | Aislar I/O de las vistas; única fuente de verdad |
| Fallback a `app/data/businesses.json` | Arranque con datos aunque no exista fichero de usuario |
| Navegación por instanciación de vistas (`page.add`) | Patrón simple actual; sin router/stack formal |
| Imports relativos a `app/` vía `sys.path` en la raíz | Permite `python main.py` y `flet run` desde la raíz |
| Idioma: inglés en código, español en UI/comentarios | Consistencia con el código existente |
| Estilos centralizados en `app/theme.py` (paleta + fábricas) | Separar estilos de la lógica: cambiar el aspecto sin tocar las vistas |
| Paleta: azul `#000D55` + acento dorado `#E8A317` + neutros fríos | Color del negocio como base; el dorado complementa el azul y resalta montos |
| Objetivos táctiles ≥44px, sin hover, scroll vertical, `keyboard_type` | La app también se usa en móvil Android/iOS |
| `upsert_customer` solo completa campos vacíos | El teléfono o la dirección de entrega de un ticket puntual no pisan los datos del cliente guardado |
| Respaldo de campos vacíos en `ClientView` (`apply_customer_fallback`) | Si el formulario no se completa, se usan los datos del cliente seleccionado; la lógica queda fuera de la vista para poder probarla |
| Clientes en `customers.json` (junto a `businesses.json`) | Reutiliza la misma mecánica de persistencia local ya existente |
| Selector de cliente como lista de tarjetas tocables | Pedido explícito: lista completa visible; objetivo táctil de 44px+ y sin depender de hover (móvil) |

---

## 6. Estado actual

- **Funcional:** alta/listado/borrado de negocios, **guardado y selección de clientes frecuentes**
  (lista tocable + respaldo de campos vacíos), conceptos con validación,
  generación de ticket (texto/SVG/PNG) y vista de comprobante.
- **Estilos:** migrados a `app/theme.py` (`main.py` + las 4 vistas); ningún color hardcodeado
  fuera de `theme.py` y `ticket_generator.py` (este último con colores fijados por tests).
- **Pruebas:** 5 ficheros unittest / 20 pruebas en verde. La única que falla
  (`test_bundled_font_supports_spanish_text`) es preexistente: falta `app/assets/fonts/NotoSans-Variable.ttf`.
- **Ventana:** fija en 700px de ancho (diseño para pantallas pequeñas/medianas).
- **Móvil:** la vista del cliente usa objetivos táctiles ≥44px, teclado `PHONE`/`NAME`,
  columnas con scroll y sin interacciones que dependan de hover.
- **Faltan en el repo:** `app/assets/`, `app/data/businesses.json`, `app/data/customers.json` (tolerados por código).

---

## 7. Pendientes / Roadmap

Tomado del README (sin cambiar):

- Edición y eliminación de negocios (hoy: solo borrado; `home_view._delete_business`)
- Historial de tickets
- Exportación a PDF
- Soporte multi-moneda
- Catálogo de servicios por negocio (`Business.services` ya existe)
- Mejoras de UX y validaciones de formularios

Añadidos con la funcionalidad de clientes:

- Editar y eliminar clientes guardados
- Buscar cliente por nombre/teléfono (hoy: lista completa visible)
- Marcar direcciones de entrega frecuentes por cliente

---

## 8. Comandos útiles

```powershell
# Ejecutar la app (desde la raíz)
python main.py
flet run

# Pruebas
python -m pytest -q
python -m unittest discover -s tests

# Entorno virtual
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Compilación APK
.\venv\Scripts\flet.exe build apk
```

---

## 9. Registro de cambios

| Fecha | Cambio | Archivos tocados |
|---|---|---|
| 2026-12-30 | Sistema de estilos: `theme.py` (paleta azul `#000D55` + dorado + fábricas de controles) y migración de `main.py` y las 4 vistas | `app/theme.py`, `app/main.py`, `app/views/home_view.py`, `app/views/add_negocio_view.py`, `app/views/client_view.py`, `app/views/ticket_view.py` |
| 2026-12-30 | **Clientes guardados:** modelo `Customer`, persistencia `customers.json` (`load/save/upsert_customer`, solo completa vacíos), lista de clientes tocables en `ClientView` con selección/deselección y respaldo de campos vacíos (`apply_customer_fallback`); 13 pruebas nuevas | `app/models/customer.py` (nuevo), `app/services/storage.py`, `app/views/client_view.py`, `tests/test_customers_storage.py` (nuevo), `tests/test_customer_fallback.py` (nuevo), `tests/test_client_view_build.py` (nuevo), `README.md` |
| 2026-12-30 | Creación de `AGENTS.md` y `context.md`, conectados por la regla de sincronización | `AGENTS.md`, `context.md` |
