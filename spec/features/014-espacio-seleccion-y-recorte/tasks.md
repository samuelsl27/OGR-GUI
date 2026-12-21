# Tareas 014 — En la entrada X,Y el espacio separa; lo rechazado, seleccionado; el mensaje, recortado cuando cambia su sitio

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite entera en
verde. Una tarea cada vez. Sale en la 0.2.7 con la spec 015 (la versión de desarrollo la pone T1; la documentación, T5).

- [x] **T1** `0.2.7.dev0`
  - Hecho cuando: `pyproject.toml` y `ogr_ui/__init__.py` dicen `0.2.7.dev0` y la suite entera está en verde. (El
    changelog se escribe en T5: `test_version_v010` no admite el de una versión sin publicar.)
- [x] **T2** El espacio separa x e y — RF-1–RF-4
  - Hace: `_pair`, el motivo y la ayuda nuevos con su español; los tests de la 0.2.0 que esperaban el rechazo.
  - Tests primero: `TestWhatIsRead`, `TestWhatIsStillRefused` y `TestWhatIsSaid` en `tests/test_space_separates_v027.py`.
  - Hecho cuando: esas clases, `test_coordinate_comma_v020`, `test_point_entry_v013`, `test_i18n_v010` y la suite
    entera están en verde.
- [x] **T3** Lo rechazado, seleccionado — RF-5
  - Tests primero: `TestTheEntryInTheBar` en `tests/test_space_separates_v027.py`.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T4** El mensaje recortado cuando cambia su sitio — RF-6–RF-8
  - Hace: `message_room` con todos los hijos; `fit_message`, el filtro de eventos y `childEvent`.
  - Tests primero: `tests/test_eliding_bar_v027.py`.
  - Hecho cuando: ese archivo, `test_status_bar_v010` y la suite entera están en verde.
- [x] **T5** D-7, el changelog, consumidores, hoja de ruta y AGENTS.md
  - Hecho cuando: D-7 dice el espacio; el changelog dice qué se encontró y qué cambia cada programa.
- [x] **T6** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde en la tabla «Validación» de la spec; la lista de diseño está
    marcada; la suite entera pasa sin filtrar y sin fugas.
