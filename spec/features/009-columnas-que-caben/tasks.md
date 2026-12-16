# Tareas 009 — Columnas de tabla que se leen enteras

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite entera en verde. Una tarea cada vez.

- [x] **T1** La versión de desarrollo — ninguno (preparación)
  - Hace: `0.2.3.dev0` en `pyproject.toml` y en `ogr_ui/__init__.py`, y el esqueleto de
    `docs/changelog/PENDIENTE_v0.2.3.md` con lo que se encontró.
  - Hecho cuando: `test_version_v010` y la suite entera están en verde.
- [x] **T2** El detector y las letras — RF-18, RF-19
  - Hace: `ogr_ui/testing/columns.py` con `cuts` e `interface_fonts`.
  - Tests primero: una tabla estrecha corta la cabecera, la celda, la casilla numérica y la lista; una
    holgada no corta nada; una lista con una entrada más ancha que ella; las letras se quitan después.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T3** El ancho y el sitio — RF-1–RF-7, RF-16, NF rendimiento
  - Hace: `ogr_ui/columns.py` con `ColumnFitter`, `fit_columns`, `fitter_of`, `widget_need`,
    `list_width` y `open_at_table_size`, sin la cabecera de dos líneas.
  - Tests primero: los controles de la casilla, `Stretch` y la última estirada; una fila fuera de la
    vista; la muestra y `widest_rows`; `floors`; el reparto entre todas, una y ninguna; sin sitio;
    `adjust` y la ventana; 100 000 filas.
  - Hecho cuando: esas clases y la suite entera están en verde.
- [x] **T4** Cuándo vuelve a medir — RF-8–RF-11
  - Tests primero: la casilla con las señales bloqueadas, el rótulo y la lista; una casilla puesta
    después; un modelo nuevo; la letra al doble; el arrastre y su olvido.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T5** La cabecera — RF-12–RF-15
  - Hace: `FittedHeader`, el partido y el cambio de cabecera con lo que se copia.
  - Tests primero: el control de las 19 columnas; dos líneas y el modelo entero, en los dos temas; su
    ayuda; `wrap_headers=False`; la cabecera del programa; las columnas ocultas y la ordenación.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T6** La lista — RF-17
  - Hace: `fit_list`.
  - Tests primero: la lista tan ancha como su entrada más larga, la ayuda de cada una, y otra vez al
    añadir una.
  - Hecho cuando: esa clase y la suite entera están en verde.
- [x] **T7** Documentación de la versión — todos los RF
  - Hace: el changelog completo, `docs/consumidores.md`, `roadmap.md`, la tabla «Estructura» de
    `AGENTS.md` y el docstring de `ogr_ui.testing`.
  - Hecho cuando: dicen lo mismo que la spec y el plan, y la suite entera está en verde.
- [ ] **T8** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde en la tabla «Validación» de la spec; la lista de
    diseño está marcada; la suite entera pasa sin filtrar y sin fugas, en serie y con `--jobs 4`; las
    suites de OGR FEM2D y de OGR-CoreBlock se han corrido contra este árbol; la CI de la PR está en
    verde.
