# Tareas 015 — Las flechas de un campo numérico, la fila elegida, la pestaña activa y los rótulos apagados

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite entera en
verde. Una tarea cada vez. Sale en la 0.2.7 con la spec 014 (la versión de desarrollo la pone su T1; la documentación,
su T5).

- [x] **T1** El estilo de la suite: flechas — RF-1, RF-2, RF-6, RF-7
  - Hace: `ogr_ui/themes/suite_style.py` (`SuiteStyle`, `install_style`, `remove_style`, `installed`).
  - Tests primero: `TestTheArrows` y `TestPuttingItOn` en `tests/test_suite_style_v027.py`.
  - Hecho cuando: esas clases y la suite entera están en verde, sin fugas.
- [x] **T2** La fila elegida — RF-3
  - Hace: `selection_mark` y la fila en `SuiteStyle`.
  - Tests primero: `TestTheChosenRow`.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T3** La pestaña activa y los rótulos apagados — RF-4, RF-5
  - Hace: la marca en las dos hojas; `toggle_off` y `_ToggleLabel`.
  - Tests primero: `TestTheActiveTab` y `TestAnIndicatorThatIsOff`.
  - Hecho cuando: esas clases, `test_themes_icons_v010`, `test_status_bar_v010` y la suite entera están en verde.
- [x] **T4** La medida en Windows — RF-1, RF-3, RF-4
  - Tests primero: `TestOnWindows`, un proceso hijo con la plataforma `windows` y cada estilo que haya.
  - Hecho cuando: en este PC da 3:1 con los cuatro estilos y en los dos temas, y el control queda por debajo; la suite
    entera está en verde.
- [x] **T5** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde en la tabla «Validación» de la spec; la lista de diseño está
    marcada; la suite entera pasa sin filtrar y sin fugas.
