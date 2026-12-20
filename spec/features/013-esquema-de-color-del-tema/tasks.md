# Tareas 013 — El esquema de color del tema

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite entera en verde. Una tarea cada vez. Sale en la 0.2.6 con la spec 012 (la versión de desarrollo la pone su
T1; la documentación, su T6).

- [x] **T1** El esquema dicho por el tema — RF-1, RF-2, RF-4–RF-7
  - Hace: `_tell_scheme`, `forget_color_scheme` y la llamada en `apply_theme`.
  - Tests primero: `TestTheSchemeOfTheTheme` en `tests/test_color_scheme_v026.py`.
  - Hecho cuando: esa clase, `test_themes_icons_v010` y la suite entera están en verde.
- [x] **T2** La medida en Windows — RF-2, RF-3
  - Hace: el proceso hijo con la plataforma `windows` y su control.
  - Tests primero: `TestOnWindows`.
  - Hecho cuando: en este PC da al menos 3:1 en los dos temas y con los dos esquemas del sistema, y el control queda
    por debajo; la suite entera está en verde.
- [x] **T3** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde en la tabla «Validación» de la spec; la lista de diseño está
    marcada; la suite entera pasa sin filtrar y sin fugas.
