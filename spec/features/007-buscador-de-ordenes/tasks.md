# Tareas 007 — El buscador de órdenes

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite entera en verde. Una tarea cada vez.

- [x] **T1** La lectura y la búsqueda, sin widget — RF-5–RF-10, RF-26
  - Hace: `ogr_ui.i18n.english_keys`; en `ogr_ui/command_search.py`, `fold`, `CommandEntry`,
    `entries` y `matching`.
  - Tests primero, en `tests/test_command_search_v021.py`, con una ventana del test:
    - las entradas son las de `menu_actions` menos lo invisible y lo excluido, una vez cada una;
    - el reciente que se rellena al desplegarse aparece sin desplegar, y cambia con la lista;
    - nombre, ruta, atajo, motivo (también el del submenú deshabilitado), marca;
    - «calculo», «CÁLCULO» y «compute» encuentran «&Cálculo» en español; palabras en cualquier
      orden; los tres grupos del orden;
    - `english_keys` en los dos idiomas y con dos claves de la misma traducción.
  - Hecho cuando: esas clases, `test_layering_v010` y la suite entera están en verde.
- [x] **T2** El buscador: la acción, abrir, escribir y cerrar — RF-1–RF-4, RF-11, RF-17–RF-23, RF-25
  - Hace: `CommandSearch` e `install`; la clave de icono `find_command`; los textos nuevos con su
    español.
  - Tests primero, con el teclado de `QTest`:
    - la acción (texto, atajo, icono, *status tip*) y Ctrl+K desde un campo de la ventana;
    - Ctrl+K tras cerrar un diálogo; la acción elegida desde un menú;
    - flechas y páginas sin sacar el cursor del campo; el primero seleccionado;
    - Escape cierra y no llega a la ventana; clic fuera; la aplicación inactiva;
    - el foco vuelve; Ctrl+K con él abierto;
    - el texto guía y el estado vacío, en los dos idiomas.
  - Hecho cuando: esas clases, `test_i18n_v010`, `test_text_census_v010`, `test_themes_icons_v010`
    y la suite entera están en verde.
- [x] **T3** Ejecutar y lo que dice cada fila — RF-12–RF-16, RF-24, NF rendimiento
  - Hace: Intro y clic ejecutan después de cerrar; una deshabilitada no; el delegado con la marca,
    la ruta, el atajo y el motivo; los cortes y el *tooltip*; el tamaño y la posición.
  - Tests primero:
    - Intro ejecuta una vez y cierra, el clic también, una marcable cambia;
    - una deshabilitada no se ejecuta y se queda abierto, y su fila dice el motivo o el de por
      defecto;
    - el papel del color en los dos temas;
    - el tamaño a 1366×768 y a 400 px;
    - 300 acciones en menos de 400 ms.
  - Hecho cuando: esas clases y la suite entera están en verde.
- [x] **T3b** Lo que añade OGR InfraBlock (cambio de la spec del 2026-12-07) — RF-27–RF-30
  - Hace: la tolerancia de la última letra; `tr_key`; `ogr_ui/testing/commands.py`; el *status tip*
    de una habilitada no es motivo.
  - Tests primero: «calculo» encuentra «Calcular» después de las exactas y una palabra corta no se
    recorta; `tr_key` gana al diccionario y una vacía no cuenta; el T31 de los dos programas con la
    ayuda; una habilitada con *status tip* no dice motivo.
  - Hecho cuando: esas clases y la suite entera están en verde.
- [x] **T4** Documentación de la versión — todos los RF
  - Hace:
    - la versión a `0.2.1.dev0`;
    - `docs/changelog/PENDIENTE_v0.2.1.md`: qué se encontró y qué hace un programa que lo quiera;
    - `docs/consumidores.md` (OGR-CoreBlock entra en la tabla) y `roadmap.md`;
    - la fila de `AGENTS.md`.
  - Hecho cuando: los archivos dicen lo mismo que la spec y el plan, `test_version_v010` está en
    verde, y la suite entera está en verde.
- [ ] **T5** Validación final — todos los RF
  - Hecho cuando:
    - cada RF tiene su test en verde en la tabla «Validación» de la spec;
    - la lista de diseño está marcada, con capturas en inglés y en español y en los dos temas;
    - la suite entera pasa sin filtrar y sin fugas, en serie y con `--jobs 4`;
    - las suites de OGR FEM2D y de OGR-CoreBlock se han corrido contra este árbol;
    - la CI de la PR está en verde en Linux, Windows y macOS.

Todos los RF de la spec (RF-1–RF-30) están en alguna tarea.
