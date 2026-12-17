# Tareas 011 — La última carpeta del programa y la ventana de un proyecto nuevo

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite entera en verde. Una tarea cada vez. Sale en la 0.2.4 con la spec 010.

- [x] **T1** La versión de desarrollo — ninguno (preparación)
  - Hace: `0.2.4.dev0` en `pyproject.toml` y en `ogr_ui/__init__.py`.
  - Hecho cuando: `test_version_v010` y la suite entera están en verde.
- [x] **T2** La carpeta del programa y el gancho del proyecto — RF-1–RF-9
  - Hace: `attach`, `LAST_FOLDER_KEY` y los cuatro pasos de `start_folder`; `remember_folder` con la preferencia.
  - Tests primero: `TestTheProgramsLastFolder`.
  - Hecho cuando: esa clase, la de `test_xy_chart_files_v010` y la suite entera están en verde.
- [x] **T3** La ventana de un proyecto nuevo — RF-10–RF-16
  - Hace: `ogr_ui/window_places.py`.
  - Tests primero: `TestTheWindowOfANewProject`.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T4** Documentación de la versión — las specs 010 y 011
  - Hace: `docs/changelog/PENDIENTE_v0.2.4.md` (`CHANGELOG_v0.2.4.md` al etiquetar), `docs/consumidores.md`, `roadmap.md` y la tabla «Estructura» de
    `AGENTS.md`.
  - Hecho cuando: dicen lo mismo que las specs y los planes, y la suite entera está en verde.
- [x] **T5** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde en la tabla «Validación» de la spec; la lista de diseño está
    marcada; la suite entera pasa sin filtrar y sin fugas, en serie y con `--jobs 4`; la de OGR-CoreBlock se ha
    corrido contra este árbol.
