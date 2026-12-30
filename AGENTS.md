# AGENTS.md — Instrucciones para agentes

Este archivo define **cómo** trabajar en este repositorio.
El estado y el conocimiento viven en **[`context.md`](context.md)** y **deben mantenerse sincronizados**.

---

## 1. Propósito del proyecto

**Ticket Digital**: app de escritorio hecha con **Python 3.13+** y **Flet 0.86.5** para gestionar
negocios, clientes y conceptos de compra, y generar tickets (texto, SVG y PNG) listos para
compartir o imprimir. Detalle completo en [`context.md`](context.md).

---

## 2. Regla principal: sincronizar `context.md`

> **Toda modificación del código obliga a actualizar `context.md` en la misma respuesta.**

Después de **cualquier** cambio (crear, editar, renombrar o eliminar archivos), revisa y corrige
en [`context.md`](context.md) las secciones que correspondan:

| Si cambiaste...             | Actualiza en `context.md`                                  |
|-----------------------------|------------------------------------------------------------|
| Estructura de archivos      | `## Estructura actual del proyecto`                         |
| API pública / clases / funcs| `## Mapa del código`                                        |
| Dependencias                | `## Dependencias`                                           |
| Decisiones / arquitectura   | `## Decisiones técnicas`                                    |
| Estado y pendientes         | `## Estado actual` y `## Pendientes / Roadmap`              |
| Cómo ejecutar o probar      | `## Comandos útiles`                                        |
| Cualquier cambio relevante  | `## Registro de cambios` (agrega una línea al inicio)       |

**Reglas de la sincronización:**

1. **Orden fijo**: primero el código, luego `context.md`. Nunca al revés.
2. **Fecha**: usa el formato `AAAA-MM-DD` del sistema en el `Registro de cambios`.
3. **Veracidad**: `context.md` solo debe contener hechos comprobables en el repo. Si no puedes
   verificarlo, no lo escribas.
4. **Sin duplicados**: no repitas en `context.md` información detallada que ya está en `README.md`;
   enlázala.
5. **Commit**: si haces commit, `context.md` debe ir incluido en el mismo commit.
6. Si el cambio es **trivial** (typo en un comentario, formato), puedes omitir el registro, pero
   nunca omitir cambios de estructura, API o dependencias.

---

## 3. Convenciones del código

- **Idioma**: identificadores en inglés; comentarios, docs y mensajes al usuario en español
  (consistente con el código existente).
- **Arquitectura por capas**:
  - `app/models/` → entidades de dominio (`Business`, `Ticket`, `TicketItem`). Sin dependencias de Flet.
  - `app/services/` → lógica pura: persistencia JSON, generación de ticket, carga de imágenes.
  - `app/views/` → pantallas Flet. Cada vista es una clase con `__init__` + `_build()` y métodos
    `_accion` privados para handlers.
  - `app/main.py` → arranque y rutas entre vistas.
- **Naming**: clases en `PascalCase`; funciones/métodos y variables en `snake_case`; handlers de
  eventos en verbos (`_save_business`, `_agregar_concepto`).
- **Persistencia**: solo a través de `app/services/storage.py`. Nunca leer/escribir JSON desde las vistas.
- **Formato de dinero**: siempre usar `format_amount()` de `app/services/ticket_generator.py`.
- **Assets**: referenciar con `image_source()` de `app/services/image_loader.py`.
- **Sin dependencias nuevas** sin justificación en `## Decisiones técnicas` de `context.md`
  (y actualiza `requirements.txt`).

---

## 4. Flujo de trabajo por tarea

1. **Leer** `context.md` antes de tocar nada (es tu memoria de la sesión).
2. **Explorar** el código implicado antes de editarlo.
3. **Implementar** el cambio respetando las convenciones de la sección 3.
4. **Probar** (ver sección 5) y corregir si algo falla.
5. **Actualizar `context.md`** (sección 2) en la misma respuesta.
6. **Reportar** al usuario: qué cambió, dónde y cómo se verifica.

---

## 5. Pruebas y validación

```powershell
# Pruebas
python -m pytest -q
python -m unittest discover -s tests

# Ejecutar la app
python main.py
```

- Si modificas `app/services/ticket_generator.py` o `app/services/storage.py`, ejecuta las pruebas
  afectadas (`tests/test_ticket_generator.py`, `tests/test_storage.py`) y añade casos si corresponde.
- Si añades una vista, verifica que la navegación desde `app/main.py` sigue funcionando.

---

## 6. Restricciones

- No romper la persistencia de `%USERPROFILE%\.ticket_digital\businesses.json`.
- No eliminar archivos de `tests/` sin justificación explícita en `context.md`.
- No tocar `.venv/`, `build/`, `__pycache__/` ni archivos ignorados por `.gitignore`.
- Mantener `README.md` y `context.md` coherentes: si cambia el uso o la estructura, actualiza ambos.

---

## 7. Relación entre archivos

```text
AGENTS.md  ──define reglas──▶  el agente  ──debe sincronizar──▶  context.md
   ▲                                │                                 │
   │                                └───── lee antes de trabajar ◀────┘
   └──────────  ambos se actualizan juntos ante cambios estructurales ──────────┘
```

- **`AGENTS.md`** = instrucciones (estables; se editan solo si cambian las reglas del proyecto).
- **`context.md`** = estado vivo (se edita con **cada** cambio de código).
