# Tareas 008 — Un rótulo de la barra que no ensancha la ventana

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite entera en verde. Una tarea cada vez.

- [x] **T1** La versión de desarrollo — ninguno (preparación)
  - Hace: la versión a `0.2.2.dev0` en `pyproject.toml` y en `ogr_ui/__init__.py`, y el esqueleto de
    `docs/changelog/PENDIENTE_v0.2.2.md` con lo que se encontró (las cifras del defecto, de la
    spec).
  - Hecho cuando: `test_version_v010` y la suite entera están en verde.
- [x] **T2** Los tamaños: la ventana no crece — RF-1–RF-5
  - Hace: `StatusLabel(QLabel)` en `ogr_ui/widgets/status_label.py`, exportada desde
    `ogr_ui.widgets`, con su `minimumSizeHint` y su `sizeHint`. El texto de una línea solo con los
    saltos de RF-11 (las marcas, en T4), guardado y rehecho cuando cambian `text()` o
    `textFormat()`. Sin interacción con el texto.
  - Tests primero, en `tests/test_status_label_v022.py`, con un `QMainWindow` del test y su
    `ElidingStatusBar`:
    - el mínimo y el preferido de la ventana, iguales con 10 caracteres y con 1 000 000; con un
      `QLabel` corriente en su lugar, distintos (el control);
    - tras `adjustSize()`, la ventana no pasa del preferido con el texto corto más el tope;
    - a la vista, el ancho de la ventana no cambia al cambiar el texto, también con `clear()`;
    - el mínimo, 6 caracteres medios, y el alto, una línea, con texto vacío y enorme; el preferido,
      el del texto corto, y el tope con uno largo; con la letra al doble, los dos se doblan.
  - Hecho cuando: esas clases, `test_layering_v010` y la suite entera están en verde.
- [x] **T3** El corte y el pintado — RF-6, RF-7, RF-13, NF rendimiento
  - Hace: `paintEvent` (el marco de la base y el texto cortado con `drawItemText`, la alineación,
    la paleta y el estado), el corte guardado, `resizeEvent`, `changeEvent` y `shown_text()`.
  - Tests primero:
    - un texto que no cabe empieza como el entero y acaba en «…»; al ensanchar el rótulo hasta que
      cabe, se ve entero; al cambiar la letra, se vuelve a cortar; uno de 20 líneas en español con
      tildes no parte ningún carácter;
    - menos sitio que 6 caracteres: lo que quepa con «…», o solo «…»;
    - con la hoja del papel `warning`, la paleta del rótulo lleva ese color, en los dos temas; un
      rótulo deshabilitado pinta con el grupo deshabilitado;
    - en `ElidingStatusBar`, el mensaje temporal se corta donde empieza el rótulo;
    - dar 1 000 000 de caracteres y pintar en una imagen, en menos de 400 ms.
  - Hecho cuando: esas clases y la suite entera están en verde.
- [ ] **T4** El texto: lo dado, los saltos y las marcas — RF-10–RF-12, RF-14
  - Hace: quitar las marcas según `textFormat()` (`RichText`, `AutoText` con
    `Qt.mightBeRichText`, `MarkdownText`; `PlainText` no) y los casos límite de los saltos.
  - Tests primero:
    - `text()` devuelve lo dado, con marcas y saltos, cortado o no;
    - «a\n\nb\n» se ve «a · b»; `\r\n`, U+2028 y U+2029 cuentan como saltos;
    - `<b>FS 1.05</b>` se ve «FS 1.05»; `a < b`, tal cual; con `PlainText`, las marcas se ven; con
      `MarkdownText`, `**FS**` se ve «FS»; `<b></b>` es vacío;
    - el nombre accesible es el texto sin marcas, y el que pone el programa manda.
  - Hecho cuando: esas clases y la suite entera están en verde.
- [ ] **T5** La ayuda emergente — RF-8, RF-9, RF-15
  - Hace: `event` con `QEvent.ToolTip`, la ayuda compuesta en HTML, el límite de 20 líneas y del
    ancho de la pantalla, y `shown_tool_tip()`.
  - Tests primero:
    - las cuatro combinaciones (cortado o no, con ayuda del programa o sin ella), y `toolTip()`
      sigue siendo la del programa;
    - la del programa cambiada mientras el texto está cortado;
    - la del programa con formato va tal cual; un texto con «<» va escapado;
    - 21 líneas dan 20 y «…»; 20 justas, sin «…»; una línea más ancha que la pantalla, cortada; la
      ayuda del programa, entera, debajo;
    - un evento de ayuda real enseña la compuesta, y sin nada que enseñar no se ve ninguna.
  - Hecho cuando: esas clases y la suite entera están en verde.
- [ ] **T6** Documentación de la versión — todos los RF
  - Hace:
    - `docs/changelog/PENDIENTE_v0.2.2.md` completo: qué se encontró, qué hace la pieza y qué tiene
      que cambiar cada programa (OGR-CoreBlock, SupraBlock, InfraBlock), como dice la spec;
    - `docs/consumidores.md` y `roadmap.md`;
    - la fila de `ogr_ui/widgets/` en la tabla «Estructura» de `AGENTS.md`.
  - Hecho cuando: los archivos dicen lo mismo que la spec y el plan, y la suite entera está en
    verde.
- [ ] **T7** Validación final — todos los RF
  - Hecho cuando:
    - cada RF tiene su test en verde en la tabla «Validación» de la spec;
    - la lista de diseño está marcada, con capturas en los dos temas de una barra con un texto
      cortado y con su ayuda;
    - la suite entera pasa sin filtrar y sin fugas, en serie y con `--jobs 4`;
    - las suites de OGR FEM2D y de OGR-CoreBlock se han corrido contra este árbol;
    - la CI de la PR está en verde en Linux, Windows y macOS.

Todos los RF de la spec (RF-1–RF-15) y el requisito no funcional de rendimiento están en alguna
tarea. RF-11 empieza en T2 (sin los saltos no se mide el preferido) y se completa en T4.
