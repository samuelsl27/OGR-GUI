# Tareas 012 — Diálogos que no cambian de tamaño cuando cambia su contenido

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite entera en verde. Una tarea cada vez. Sale en la 0.2.6 con la spec 013.

- [x] **T1** La versión de desarrollo — ninguno (preparación)
  - Hace: `0.2.6.dev0` en `pyproject.toml` y en `ogr_ui/__init__.py`.
  - Hecho cuando: `test_version_v010` y la suite entera están en verde.
- [x] **T2** La zona desplazable — RF-1–RF-6
  - Hace: `SteadyScrollArea` en `ogr_ui/dialog_size.py`.
  - Tests primero: `TestTheScrollArea` en `tests/test_steady_dialogs_v026.py`.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T3** La función y la medida al enseñarse — RF-7–RF-9, RF-12–RF-21
  - Hace: `hold_buttons`, la medida del primer `Show` y la condición de RF-19 en `_WrappedHeight`.
  - Tests primero: `TestHoldButtons`, `TestSteadyDialogs` (el recorrido en inglés y en español, al tamaño de apertura
    y encogido) y sus controles.
  - Hecho cuando: esas clases, `test_dialog_guards_v010` y la suite entera están en verde.
- [x] **T4** Las páginas de las pestañas — RF-10, RF-11
  - Hace: la visita de las páginas antes de medir.
  - Tests primero: `TestTabPages` (una página que pide más ancho al enseñarse, anidada y como contenido entero; las
    señales no llegan; la pestaña de antes se queda).
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T5** La evidencia de los programas — RF-15–RF-17
  - Hace: los tests de diálogos de OGR SupraBlock e InfraBlock con la pieza en lugar de su copia, desde una carpeta
    temporal y sin tocar sus repositorios.
  - Hecho cuando: los dos dan verde, o lo que no dé está dicho con su causa.
- [x] **T6** Documentación de la versión — las specs 012 y 013
  - Hace: `docs/changelog/CHANGELOG_v0.2.6.md`, `docs/consumidores.md`, `roadmap.md` y la tabla «Estructura» de
    `AGENTS.md`.
  - Hecho cuando: dicen lo mismo que las specs y los planes, y la suite entera está en verde.
- [x] **T7** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde en la tabla «Validación» de la spec; la lista de diseño está
    marcada; la suite entera pasa sin filtrar y sin fugas, en serie y con `--jobs 4`; la de OGR-CoreBlock se ha
    corrido contra este árbol.
