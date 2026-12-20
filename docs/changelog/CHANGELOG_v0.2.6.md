# OGR GUI 0.2.6 — 2026-12-20

Dos cambios compatibles que piden los programas de bloques:

- [spec 012](../../spec/features/012-dialogos-que-no-cambian-de-tamano/spec.md): **diálogos que no
  cambian de tamaño cuando cambia su contenido**. Lo pide OGR SupraBlock (su R01-39), con lo que añade OGR
  InfraBlock (su R01-27), en `Block/Promps/2026_12_19_suprablock_pide_ogr_gui_y_coreblock_dialogos_que_no_cambian_de_alto.md`;
- [spec 013](../../spec/features/013-esquema-de-color-del-tema/spec.md): **el tema dice a Qt su esquema de
  color**. Lo pide OGR SupraBlock (su R01-23), en
  `Block/Promps/2026_12_18_suprablock_pide_ogr_gui_esquema_de_color_del_tema.md`.

## 1. Qué cambia

| Pieza | 0.2.5 | 0.2.6 |
|---|---|---|
| `ogr_ui.dialog_size.SteadyScrollArea` | — | nueva: una zona desplazable que, hasta que su diálogo se enseña, pide su contenido entero (el ancho mínimo más la barra vertical, el alto del texto partido a ese ancho, y como tamaño preferido el del contenido, sin el tope de 36 × 24 líneas de `QScrollArea`) y, al enseñarse, se queda con ese ancho como mínimo y 4 líneas de alto; sin fondo propio |
| `ogr_ui.dialog_size.hold_buttons(dialog, body, at_least=QSize(0, 0), reserve=())` | — | nueva: mete `body`, ya en el diseño del diálogo, en una `SteadyScrollArea` en su sitio y con su estiramiento, y la devuelve. Al enseñarse el diálogo la primera vez: hace los recálculos pendientes, enseña cada página de sus pestañas (anidadas también) al tamaño de apertura sin volver al bucle de eventos y sin que el programa oiga las señales, fija el mínimo del diálogo en el de su contenido entero (no más alto que la pantalla) y lo abre a su tamaño, no menor que `at_least`, más una línea por cada etiqueta de `reserve` oculta o vacía. `ValueError`, sin tocar el diálogo, si `body` no está en el diseño o el diálogo ya tiene una zona |
| `ogr_ui.dialog_size.hold_wrapped_height` | sube el mínimo con cada recálculo | igual, salvo en un diálogo con `hold_buttons`: no toca su mínimo |
| `ogr_ui.themes.apply_theme(app, name)` | pone la paleta y la hoja | antes, dice a Qt el esquema del tema (`Qt.ColorScheme.Dark` para `"dark"`, `Light` para lo demás), si la plataforma y Qt (6.8 o posterior) lo admiten |
| `ogr_ui.themes.forget_color_scheme(app=None)` | — | nueva: devuelve el esquema al del sistema (los tests, regla 5) |

`open_at_content_size`, `WrappingCheckBox`, `VerticalScrollArea`, la paleta y las hojas de los temas no
cambian.

## 2. Qué se encontró

**Los diálogos.** Un diálogo de Qt toma como mínimo el de su contenido y crece en cuanto ese mínimo pasa de
su tamaño; `hold_wrapped_height` lo vuelve a subir con cada recálculo. Medido por los programas con la
0.2.5: «Propiedades de bulón» de SupraBlock encogido a su mínimo crecía 156 px con un bulón definido por
el usuario y se ensanchaba 15 px con «Cable»; en InfraBlock, el motivo rojo de un formulario lo alargaba
18 px y la pestaña «Joint Properties» ensanchaba «Input Data» 172 px. Al pasarlo aquí:

- El editor de propiedades de junta de OGR-CoreBlock pide más ancho mínimo la primera vez que se enseña
  (+449 px en InfraBlock, +646 offscreen según OGR-CoreBlock). Medir sin enseñar las páginas abría el
  diálogo estrecho. Por eso se visitan antes de medir, y se invalida el diseño: una `QScrollArea` no oye
  que su contenido cambie de mínimo.
- Qt marca un mínimo como puesto a mano solo si cambia de valor, y el diseño acaba de poner el mismo: hay
  que pasar por `setMinimumSize(0, 0)` (sin eso, los tests de «encogido al mínimo» fallan).
- `EditorDialog` de OGR-CoreBlock llama a `open_at_content_size` en su `showEvent`, que corre **después**
  del filtro que mide: la guarda del texto partido se instalaba después y bajaba el mínimo. Ahora no lo toca
  en un diálogo con `hold_buttons` (RF-19); aun así, OGR-CoreBlock deja de llamarla (§4).
- El tamaño de partida por defecto de las copias (480 × 320) es el de `EditorDialog`: aquí es 0 × 0, y lo
  pasa quien lo quiera (regla 10).

**El esquema.** El estilo `windows11` de Qt dibuja el cuadro de una casilla y de un botón de opción según el
esquema de color que cree del sistema, no según la paleta. Medido aquí (Windows 11, PySide6 6.12.0, en un
proceso con la plataforma `windows`), el contraste del cuadro de una casilla sin marcar con su fondo:

| Sistema | Tema | 0.2.5 | 0.2.6 |
|---|---|---|---|
| claro | claro | 5,84 | 5,84 |
| claro | oscuro | **1,33** | 6,09 |
| oscuro (simulado) | claro | 6,77, con la paleta **oscura** guardada como la del tema claro (luminosidad 30 de 255) | 5,84, con la clara (243) |
| oscuro (simulado) | oscuro | 6,09 | 6,09 |

El botón de opción, igual (1,34 en el caso del defecto). La fila del sistema oscuro es la otra cara del
defecto: `apply_theme` guardaba la paleta de la plataforma la primera vez como la del tema claro, y con
Windows en oscuro esa paleta era oscura. Por eso el esquema se dice antes de guardarla. En la plataforma
`offscreen`, fijar el esquema no hace nada (sigue `Unknown`) y no falla.

## 3. Tests

- `tests/test_steady_dialogs_v026.py` (24 casos): la zona (RF-1–RF-6); su sitio, el error y una zona por
  diálogo (RF-7, RF-8, RF-21); un diálogo de prueba con pestañas anidadas, una página que pide 400 px más
  al enseñarse, listas, casillas, opciones, una nota partida y un motivo, recorrido en inglés y en español,
  al tamaño de apertura y encogido al mínimo: ni su tamaño ni OK se mueven, y el mismo diálogo con
  `open_at_content_size` (el control) crece y mueve OK; la reserva del motivo; una fila de 600 px en el
  diálogo encogido; una fila que crece al enseñarse; un contenido más alto que la pantalla; el tamaño que
  da el usuario; la guarda del texto partido (RF-9–RF-20). Quitar la visita de las páginas, el paso por
  0 × 0 o la condición de RF-19 hace fallar sus tests; quitar el vaciado de los recálculos pendientes, no
  (la medida invalida y activa el diseño): se queda por lo que SupraBlock midió en «Propiedades de bulón».
- `tests/test_color_scheme_v026.py` (7 casos): el esquema de cada tema, dicho antes de guardar la paleta;
  un Qt sin esquemas; `forget_color_scheme`; y en Windows, en un proceso con la plataforma `windows`, la
  tabla de arriba (al menos 3:1 en los dos temas con el sistema claro y oscuro; la paleta clara guardada;
  el control, por debajo de 3). Fuera de Windows o sin el estilo `windows11`, lo dice y no mide.
- Como evidencia, fuera de la suite y sin tocar sus repositorios: los tests de diálogos de OGR SupraBlock
  (`test_steady_dialogs_r01_39.py`, 9 de 9; 85 aperturas por la pieza) y de OGR InfraBlock
  (`test_steady_dialogs.py`, 7 de 7; 20 clases de diálogo) en verde con `hold_buttons` de `ogr_ui` en lugar
  de su copia.
- La suite entera de este repositorio, 730 de 730, en serie y con `--jobs 4`. La de OGR-CoreBlock (`06a73ba`, en
  una copia exportada) contra este árbol: 1263 en verde y 8 en rojo, ninguno de `ogr_ui`: 2 por ser una copia
  exportada (sin git; la versión instalada frente a la de la copia) y 6 de tiempos, que fallan igual con la 0.2.5
  instalada corridos aparte en este PC.

## 4. Qué tiene que hacer un programa

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.6` y hacer el punto 2 de la petición de los diálogos:
  en `EditorDialog.__init__`, después de su diseño,
  `self.scroll = hold_buttons(self, editor, QSize(480, 320), reserve=self.reason_label)`, y dejar de llamar
  a `open_at_content_size` en `showEvent`. `dialog.editor` sigue siendo el editor; el motivo y los botones,
  fuera de la zona.
- **OGR SupraBlock**: con la etiqueta de OGR-CoreBlock que lo traiga, borrar `gui/steady_dialogs.py`
  (`SteadyEditorDialog` vuelve a ser `EditorDialog`) y llamar a `ogr_ui.dialog_size.hold_buttons` en
  «Configuración del proyecto»; borrar `gui/theme.py` y llamar a `ogr_ui.themes.apply_theme`, con
  `forget_color_scheme` en lugar de su `forget_scheme` en los tests; en
  `test_theme_r01_23.py::test_on_windows_a_check_box_reads_in_both_themes_and_the_spanish_panel_fits`,
  quitar la línea que espera el defecto (`ogr_gui_dark < 3.0`).
- **OGR InfraBlock**: con esa etiqueta, borrar su `gui/steady_dialogs.py` y llamar a `hold_buttons` de
  `ogr_ui` en los mismos sitios (`FormDialog`, «Input Data», el analizador de combinaciones, «Shotcrete
  Properties»); sus `hold_editor` sobran cuando `EditorDialog` lo haga. El esquema le llega sin hacer nada.
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada.
