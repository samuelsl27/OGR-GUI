# Tareas 010 — El buscador de órdenes: palabras de búsqueda y la lupa que sigue al tema

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite entera en verde. Una tarea cada vez. La versión de desarrollo (`0.2.4.dev0`) y el changelog son
de la T1 y la T4 de la spec 011, que sale en la misma versión.

- [x] **T1** Las palabras de búsqueda — RF-1–RF-10
  - Hace: `SEARCH_WORDS`, `CommandEntry.words` y el rango 4 de `matching`.
  - Tests primero: `TestSearchWords`.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T2** La lupa que sigue al tema — RF-11, RF-12
  - Hace: `CommandSearch.changeEvent` y su temporizador.
  - Tests primero: `TestTheIconFollowsTheTheme`.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T3** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde en la tabla «Validación» de la spec; la lista de
    diseño está marcada; la suite entera pasa sin filtrar y sin fugas; la de OGR-CoreBlock se ha
    corrido contra este árbol.
