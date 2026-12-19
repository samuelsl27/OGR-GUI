# Spec 009 — Columnas de tabla que se leen enteras

> Estado: hecha (2026-12-16, v0.2.3). Aprobada el 2026-12-16: la propietaria pasó la petición de
> SupraBlock y pidió el encargo entero, hasta cerrar la petición, sin parar en cada puerta.

## Contexto y objetivo

Qt tiene tres maneras de dar ancho a las columnas de una tabla (`ResizeToContents`,
`resizeColumnsToContents` y `Stretch`, con `setStretchLastSection`), y las tres cortan lo que la
tabla enseña aunque sobre sitio. Lo pide la sesión de OGR SupraBlock el 2026-12-16
(`Block/Promps/2026_12_16_suprablock_pide_ogr_gui_columnas_que_caben.md`, corrección R01-14 de su
revisión 01, «columnas y cabeceras que no se leen», prioridad media), con copia a OGR InfraBlock y a
OGR-CoreBlock, cuyas tablas usan los mismos modos de Qt. Lo midió en Windows (Segoe UI 9), tabla a
tabla:

- Una casilla numérica puesta en una celda (`setCellWidget`) enseñaba solo las flechas o cortaba el
  número («0 kF»). Qt mide la casilla por lo que pide, no por el texto que enseña. No vuelve a
  medir cuando ese texto cambia, porque la casilla lo escribe con las señales de su línea
  bloqueadas. Y la casilla recibe el rectángulo del texto de la celda (`SE_ItemViewItemText`), unos
  7 px menos que la columna.
- La columna `Stretch` se queda con lo que sobra aunque sea menos que su contenido («Facto…»,
  «Slidin…»), y la última estirada deja un tercio de la tabla vacío.
- La cabecera va en una línea: en una tabla de 19 columnas de números cortos, las columnas sumaban
  3 061 px porque sus cabeceras («Force to Prevent Toppling (kN/m)») eran tres veces más anchas que
  los números.
- Una ventana cuya tabla es lo principal se abría a un tamaño escrito a mano (900 × 360), y la
  tabla quedaba fuera.

El defecto se ha reproducido en `ogr_ui` el 2026-12-16 (sin pantalla, con Segoe UI 9 cargada y el
tema claro), solo con Qt:

- Una casilla numérica en una columna `ResizeToContents` cuyo rango, sufijo y valor cambian después
  de ponerla (como cuando el programa elige otra variable): la columna se queda en 67 px y la
  línea de la casilla tiene 48 px para «-123456.75 kPa», que pide 79.
- Una columna `Stretch` con «Factor of safety (critical)»: 89 px para 134.
- 19 columnas de «-422.44» con la cabecera «Force to Prevent Toppling (kN/m)» y
  `resizeColumnsToContents`: 3 895 px para 874 de números.
- Dos columnas cortas con la última estirada en una tabla de 573 px: la segunda se queda con 522.

SupraBlock ya lo ha arreglado con una pieza suya (`ogr_suprablock/gui/columns.py`) y un detector de
cortes en sus tests. Lo necesitan las tablas de InfraBlock y de OGR-CoreBlock, y lo puede necesitar
cualquier programa: entra en `ogr_ui` y se mueve, no se copia. SupraBlock no depende del cambio para
seguir; cuando llegue en una etiqueta, quita su copia.

## Usuarios / actores

- El programa que enseña tablas (OGR SupraBlock y OGR InfraBlock, por el `[gui]` de OGR-CoreBlock;
  OGR-CoreBlock en sus editores; cualquier otro que lo quiera).
- El ingeniero que lee esas tablas: cada número, cada cabecera y cada lista de una celda, enteros.
- Los tests de cada programa, que comprueban que sus tablas no cortan nada.

## Historias de usuario

- H1: Como ingeniero quiero leer enteros los números, las listas y las cabeceras de una tabla, para
  no confundir un valor cortado con otro.
- H2: Como ingeniero quiero que una tabla con sitio de sobra no deje columnas vacías ni corte otras,
  y que una ventana de una tabla se abra con la tabla a la vista.
- H3: Como programa quiero dar a una tabla su ajuste con una línea, y elegir qué columnas se quedan
  con lo que sobra y si la cabecera puede ir en dos líneas.
- H4: Como test de un programa quiero saber qué corta una tabla, medido con Qt y no con el código
  que la ajusta.

## Requisitos funcionales (EARS)

**El ancho de cada columna**

- **RF-1** (ubicuo): EL SISTEMA dará una función con la que el programa ajusta las columnas de una
  tabla (`QTableView` o `QTableWidget`) desde ese momento, con una sola llamada.
- **RF-2** (ubicuo): EL SISTEMA dará a cada columna visible el ancho de su contenido y de su
  cabecera, el mayor de los dos, y nunca menos que el mínimo de sección de la cabecera.
- **RF-3** (ubicuo): EL SISTEMA medirá el contenido de una columna con el delegado de la tabla, en
  cada fila hasta 500. Con más filas, en 500 repartidas por la tabla, la última y las que el modelo
  nombre en `widest_rows()`, si lo tiene.
- **RF-4** (ubicuo): EL SISTEMA medirá una casilla puesta en una celda por lo que enseña, más lo que
  el estilo deja alrededor del texto de la celda: una lista, su entrada más larga (con su icono); una
  casilla numérica, el texto de su línea más su marco y sus flechas; un rótulo, su texto; otra
  casilla, lo que pide.
- **RF-5** (opcional): DONDE el programa dé el ancho de la casilla de una columna antes de que tenga
  filas, EL SISTEMA no dará a esa columna menos que ese ancho.

**El sitio que sobra o que falta**

- **RF-6** (estado): MIENTRAS la tabla tenga más sitio que la suma de sus columnas, EL SISTEMA
  repartirá lo que sobra a partes iguales entre las columnas que el programa nombre (todas, si no
  nombra ninguna; ninguna, si nombra una lista vacía).
- **RF-7** (no deseado): SI la tabla tiene menos sitio que la suma de sus columnas, ENTONCES EL
  SISTEMA conservará el ancho de cada columna y la tabla se desplazará; no recortará ninguna.

**Cuándo vuelve a medir**

- **RF-8** (evento): CUANDO cambien las filas, las columnas, los datos o las cabeceras del modelo, o
  la tabla reciba otro modelo, EL SISTEMA volverá a medir, una vez, al volver al bucle de eventos.
- **RF-9** (evento): CUANDO se ponga o se quite una casilla de una celda, o una casilla de una celda
  cambie lo que enseña (su entrada elegida o sus entradas, el texto de su línea aunque se escriba con
  las señales bloqueadas, el texto de un rótulo), EL SISTEMA volverá a medir.
- **RF-10** (evento): CUANDO cambien la letra, el estilo o el idioma de la tabla, o su tamaño, EL
  SISTEMA volverá a medir o a repartir.
- **RF-11** (evento): CUANDO el usuario arrastre el borde de una columna, EL SISTEMA conservará el
  ancho que le dio hasta que cambien las columnas de la tabla (otras cabeceras o otro número).

**La cabecera**

- **RF-12** (opcional): DONDE la cabecera pueda ir en dos líneas (de partida, sí), SI la cabecera de
  una columna es más ancha que su contenido y tiene espacios, ENTONCES EL SISTEMA la pintará en dos
  líneas, partida por el espacio que deja las dos más parecidas de ancho, y el alto de la cabecera
  será el de las dos líneas.
- **RF-13** (ubicuo): EL SISTEMA no cambiará el texto de la cabecera en el modelo: el salto solo se
  pinta y se mide.
- **RF-14** (no deseado): SI la cabecera de una columna no cabe en su ancho (una columna estrechada a
  mano), ENTONCES EL SISTEMA cortará con «…» cada una de sus líneas y su ayuda emergente dará la
  cabecera entera, salvo que el modelo dé una ayuda propia.
- **RF-15** (no deseado): SI la tabla tiene una cabecera de una clase propia del programa, ENTONCES
  EL SISTEMA la conservará, con la cabecera en una línea.

**La ventana de una tabla y las listas**

- **RF-16** (opcional): DONDE el programa lo pida, EL SISTEMA hará que la tabla pida como tamaño el
  de su contenido, y dará una función que abre una ventana a ese tamaño, nunca menor que un mínimo,
  dentro de la pantalla y centrada en la ventana de la que sale.
- **RF-17** (ubicuo): EL SISTEMA dará una función con la que una lista (`QListView` o `QListWidget`)
  es tan ancha como su entrada más larga y da cada entrada entera en su ayuda emergente.

**El detector de los tests**

- **RF-18** (ubicuo): EL SISTEMA dará a los tests de cada programa una función que dice lo que una
  tabla o una lista no enseña entero: una cabecera (cada una de sus líneas) o su alto, una celda (lo
  que pide su delegado), una lista, una casilla numérica o un rótulo de una celda, una entrada de una
  lista. Lo mide con las piezas de Qt, no con el ajuste.
- **RF-19** (ubicuo): EL SISTEMA dará a los tests una manera de medir con la letra de la interfaz
  de Windows sin pantalla, donde Qt no tiene letras, y de dejar la letra como estaba después. Las
  fuentes de iconos registradas antes (las de qtawesome, que deja cualquier ventana con iconos) no
  son letras: con ellas también mide con la letra de la interfaz (cambio del 2026-12-19, abajo).

## Requisitos no funcionales

- **Rendimiento**: ajustar una tabla de 100 000 filas y 10 columnas tarda menos de 400 ms (D-5).
- **Plataformas**: Linux, Windows y macOS, en la CI.
- **Idiomas**: la pieza no tiene textos suyos. Las cabeceras y las celdas las da y las traduce el
  programa; «…» es un signo.
- **Temas**: claro y oscuro; mide con la hoja de estilo de cada uno.
- **Capas**: sin el núcleo ni ningún programa.
- **Memoria**: la pieza vive como hija de la tabla y no guarda una referencia de Python a ella
  (como `dialog_size`), así que se va con la tabla.

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-1**: se pone con una llamada sobre la tabla del programa, que sigue siendo suya; el modelo, la
  cabecera del modelo y la ordenación no cambian (RF-1, RF-13, RF-15).
- **D-2**: no tiene colores propios; la cabecera la pinta la hoja del tema (RF-12).
- **D-6**: no tiene textos propios; el idioma lo cambia el programa, y la tabla se vuelve a medir
  (RF-10).
- **D-10**: los anchos salen de la letra de la tabla y del estilo, así que crecen con la letra
  grande del sistema; nada se corta (RF-2, RF-4, RF-7, RF-14).
- La decisión de la suite «lo que no cabe se corta con «…» y se lee entero en su ayuda» (D325, D355)
  llega a las cabeceras (RF-14) y a las listas (RF-17).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [x] No importa el núcleo ni ningún programa; lo que es de un programa llega como argumento
      (`test_layering_v010`; la tabla, sus columnas elásticas y sus suelos los da el programa).
- [x] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; ningún texto queda fuera del
      censo (`testing/texts`) sin una excepción con su porqué. No tiene textos suyos: «…» es un
      signo, y el censo no cambia.
- [x] Sus colores salen de `theme_color()`; probada en los dos temas. No tiene colores suyos: la
      cabecera la pinta la hoja del tema; las medidas, probadas en los dos.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5): las letras, el tema y la hoja
      se restauran.

**Tabla, lista**
- [x] Lo que no cabe se corta con «…» y se puede leer entero: la cabecera estrechada a mano, línea
      a línea, y entera en su ayuda (RF-14); la entrada de una lista, en su ayuda (RF-17).
- [x] Una ventana no cambia de tamaño mientras se usa: sin sitio, la tabla se desplaza (RF-7); con
      `adjust`, se abre 8 caracteres más ancha que su contenido.

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.3). Nada de lo que hay cambia. La pieza es nueva, y un
programa que no la usa no nota nada.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la etiqueta que la traiga, y puede
  ajustar con ella las tablas de sus editores (`ogr_coreblock/ui/editors/`: `bolts.py`,
  `orientations.py`, `standards.py`).
- **OGR SupraBlock**: con la etiqueta siguiente de OGR-CoreBlock, cambia
  `ogr_suprablock.gui.columns` por `ogr_ui.columns` y su detector de `tests/_columns.py` por
  `ogr_ui.testing.columns`, y quita las dos copias.
- **OGR InfraBlock**: lo mismo con sus tablas (`ogr_infrablock/gui/`: `automation_dialog.py`,
  `coordinate_table.py`, `statistics_dialog.py` y las demás).
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada. Lo pueden usar en cualquier tabla.

## Casos límite

- Una tabla sin modelo, o sin filas: las columnas miden su cabecera (o el ancho de RF-5).
- Una columna oculta: no se mide ni se toca; se conserva oculta al cambiar la cabecera.
- Una cabecera sin espacios más ancha que su contenido: va en una línea y la columna toma su ancho.
- Una cabecera de una línea que no cabe en una columna estrechada a mano: «…» y su ayuda, entera.
- Una cabecera vacía o una tabla con la cabecera oculta: se mide el contenido; la cabecera sigue
  oculta.
- 100 000 filas: se mide la muestra de RF-3; una fila larga que el modelo no nombra puede quedar
  cortada (es lo que `widest_rows()` evita).
- La tabla se destruye con su ajuste pendiente: no pasa nada.
- `fit_columns` dos veces sobre la misma tabla: devuelve el mismo ajuste, sin cambiar sus opciones.
- La tabla con la ordenación activa: la cabecera nueva conserva el indicador y la ordenación.
- Una ventana de una tabla más ancha que la pantalla: se abre al ancho de la pantalla y la tabla se
  desplaza.

## Fuera de alcance

- El alto de las filas y la cabecera vertical.
- `QTreeView` y otras vistas con cabecera: la función acepta tablas.
- Cabeceras de más de dos líneas, o partidas por otra cosa que un espacio.
- Que la pieza se ponga sola en todas las tablas de un programa: cada programa la llama en las
  suyas (SupraBlock tiene un censo en sus tests que lo comprueba).
- Cambiar el ancho que da Qt a una tabla que no la usa.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- Cada defecto de «Contexto» tiene su control: el mismo caso con el modo de Qt corta, y con la
  pieza no.
- La lista de diseño marcada.
- El changelog de la 0.2.3 dice qué se encontró (las cifras de arriba) y qué tiene que cambiar cada
  programa; `docs/consumidores.md` al día.

## Validación

2026-12-16, en la rama `dev/009-columnas-que-caben` (Windows, PySide6 6.12.0 del `.venv`). La suite
entera, sin filtrar y sin fugas, da **669 casos y 669 en verde**, en serie y con `--jobs 4`. Los
tests nuevos son los 30 casos de `tests/test_columns_v023.py`, con Segoe UI cargada por
`interface_fonts`; con la carpeta de letras escondida (Qt sin ninguna letra) pasan también.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheWidthOfEachColumn.test_it_fits_a_table_only_and_once` | verde |
| RF-2 | `TestTheControlsCutAndTheFittingDoesNot` (sus tres casos); `TestTheHeader.test_nineteen_long_headers_control_and_fitting`, `test_a_header_without_spaces_takes_its_width`, `test_on_one_line_when_the_program_says_so` | verde |
| RF-3 | `TestTheWidthOfEachColumn.test_a_wide_row_out_of_sight_counts`, `test_a_large_table_is_measured_on_a_sample_and_the_rows_named` | verde |
| RF-4 | `TestTheControlsCutAndTheFittingDoesNot.test_a_number_box_whose_text_grows`; `TestWhenItMeasuresAgain.test_boxes_that_change_what_they_show_in_both_themes` | verde |
| RF-5 | `TestTheWidthOfEachColumn.test_a_floor_for_a_column_with_no_rows` | verde |
| RF-6 | `TestTheWidthOfEachColumn.test_the_room_left_is_shared_among_all_one_or_none`; `TestTheControlsCutAndTheFittingDoesNot.test_a_last_section_stretched_and_the_room_shared` | verde |
| RF-7 | `TestTheWidthOfEachColumn.test_without_room_the_table_scrolls_and_cuts_nothing`; `TestTheControlsCutAndTheFittingDoesNot.test_a_stretched_column` | verde |
| RF-8 | `TestWhenItMeasuresAgain.test_a_new_model_rows_and_headers` | verde |
| RF-9 | `TestWhenItMeasuresAgain.test_boxes_that_change_what_they_show_in_both_themes`; `TestTheControlsCutAndTheFittingDoesNot.test_a_number_box_whose_text_grows` (con las señales bloqueadas) | verde |
| RF-10 | `TestWhenItMeasuresAgain.test_a_larger_font`; `TestTheWidthOfEachColumn.test_the_room_left_is_shared_among_all_one_or_none` (el tamaño) | verde |
| RF-11 | `TestWhenItMeasuresAgain.test_a_width_dragged_is_kept_until_the_columns_change` | verde |
| RF-12 | `TestTheHeader.test_on_two_lines_and_the_model_keeps_it_whole_in_both_themes`, `test_nineteen_long_headers_control_and_fitting`, `test_on_one_line_when_the_program_says_so` | verde |
| RF-13 | `TestTheHeader.test_on_two_lines_and_the_model_keeps_it_whole_in_both_themes` | verde |
| RF-14 | `TestTheHeader.test_a_header_narrowed_by_hand_says_itself_whole`, `test_each_line_is_cut_with_an_ellipsis` | verde |
| RF-15 | `TestTheHeader.test_a_header_of_the_program_is_kept`, `test_hidden_columns_sorting_and_a_hidden_header_are_kept` | verde |
| RF-16 | `TestTheWidthOfEachColumn.test_the_table_asks_for_its_content_and_its_window_opens_at_it` | verde |
| RF-17 | `TestTheList.test_as_wide_as_its_longest_entry_each_whole_in_its_tooltip` | verde |
| RF-18 | `TestTheDetector` (sus cuatro primeros casos) | verde |
| RF-19 | `TestTheDetector.test_the_fonts_are_put_back` | verde |
| NF rendimiento | `TestTheWidthOfEachColumn.test_a_hundred_thousand_rows_within_the_threshold` (unos 125 ms en este PC) | verde |
| Casos límite | `TestWhenItMeasuresAgain.test_a_table_deleted_with_its_fitting_pending`; `TestTheWidthOfEachColumn.test_it_fits_a_table_only_and_once` (dos llamadas) | verde |

**Lo que se encontró al validar**: Qt mide una sección de la cabecera en negrita
(`QHeaderView::sectionSizeFromContents`), porque pinta así la sección resaltada. La copia de
SupraBlock medía sin negrita: 180 px para «Force to Prevent Toppling (kN/m)» cuando Qt pide 191. La
pieza y el detector miden como Qt (`header_font`); lo comprueba
`test_on_one_line_when_the_program_says_so`, que compara con la medida de Qt.

**La lista de diseño** está marcada arriba, mirando la pieza. Hay capturas sin pantalla con Segoe UI
9, en los dos temas, de una tabla de 1100 px con siete columnas: tres cabeceras de fuerzas en dos
líneas, una casilla numérica con «-123456.75 kPa», una lista con «Joint 4 (45/052) · cohesion (kPa)»
que se queda con lo que sobra, y una fila elegida (su cabecera en negrita cabe). `cuts` no encuentra
nada en ninguna de las dos.

**Las suites de los programas que fijan `ogr-gui`**, contra este árbol (por delante en el
`PYTHONPATH`; `ogr_ui` 0.2.3.dev0 desde `GUI/OGR-GUI`):

- **OGR FEM2D** (`3f62ef3`), con `--jobs 4`: 2965 casos, 2962 en verde. Falla
  `test_the_installed_one`, como tiene que fallar contra otro árbol (fija la v0.2.0). Fallaron
  también `test_the_default_grace_stops_between_stages` y `test_during_the_ssr`, de tiempos, con la
  suite de OGR-CoreBlock corriendo a la vez; sus dos archivos, solos, dan 11 de 11.
- **OGR-CoreBlock** (`c1416a6`, su `main`, exportado sin git porque su copia de trabajo tenía cambios
  de otra sesión): 1231 casos, 1222 en verde. Los 9 que fallan no son de `ogr_ui`: ocho son de
  tiempos (el runner avisaba «CPU 100 % busy», con la suite de FEM2D a la vez) y
  `test_the_listing_uses_git_and_falls_back_to_the_tree` necesita git.
  **Los ocho de tiempos no se repitieron solos.** Son `test_geometry_batches` (el de cien
  partes), `test_rule9` (dos, el del millón de caracteres y el del repositorio entero), `test_statistics_batches`, `test_strength_batches`,
  `test_support_batches`, `test_ui_editors_timing` y `test_ui_stereonet_output` (el arrastre con
  veinte planos: 1380 ms para 30 pasos, con 1 s de tope). Para repetirlos hacía falta la máquina
  libre, y otras sesiones lanzaban sus suites de FEM2D y de CoreBlock una tras otra. Un intento con
  solo esos archivos coincidió con la suite de CoreBlock de otra sesión durante unos 20 s, y fallaron
  los dos de geometría (el de cien partes y el de sesenta): no vale como corrida limpia, y pudo enturbiar los tiempos de aquella. La
  propietaria decidió cerrar sin esperar (2026-12-16). Ninguno de los ocho mide una tabla: son de
  cálculo, de la regla 9, del editor de bulones y de la estereográfica. Queda que OGR-CoreBlock los vea
  en verde al subir su `[gui]` a la `v0.2.3`.

**CI** de la [PR #14](https://github.com/samuelsl27/OGR-GUI/pull/14), sobre el commit `cb6b5dd`: en
verde en Linux y Windows (Python 3.11, 3.12 y 3.13), en macOS (3.12) y la licencia.

## Cambio del 2026-12-19: las fuentes de iconos no son letras (RF-19)

**Qué se encontró.** La suite de OGR SupraBlock en serie fallaba en un solo test
(`test_columns.py::test_the_detector_finds_what_a_table_cuts_and_nothing_in_a_roomy_one`), que
pasaba solo y en paralelo: `cuts` veía cortada una lista de 220 px con «Joint 4 (45/052) ·
cohesion (kPa)», que pedía 426. Con un test sonda entre cada archivo de la corrida, el estado
cambiaba tras el primer archivo que abre una ventana del programa: la ventana construye iconos,
qtawesome registra sus 12 fuentes (`codicon`, `Font Awesome 5/6 …`, `Phosphor`…) una vez por
proceso y no las quita nunca, y `interface_fonts()` decidía con `if not QFontDatabase.families()`.
Con la lista no vacía no cargaba Segoe UI ni la ponía en la aplicación, y el texto se medía con una
fuente de iconos o con cajas de un em. Además decía «hay letras» (`bool(families())`). Un archivo
que solo construye un icono, delante de `test_columns.py`, basta para el fallo.

Qt no distingue una fuente de iconos de una de texto: las de qtawesome dicen escribir latín
(`QFontDatabase.writingSystems`), y la letra de la aplicación puede resolverse a `codicon`.

**Qué cambia.** `interface_fonts()` carga las letras de Windows cuando **falta Segoe UI** y la
carpeta de letras de Windows existe, haya o no otras familias; y dice si mide con letras de verdad:
con Segoe UI donde está esa carpeta, con las letras del sistema en Linux y macOS. Lo demás, igual:
lo que añade lo quita después y la letra de la aplicación vuelve a la que era.

**Test.** `TestTheDetector.test_an_icon_font_is_no_letter`: registra una fuente de iconos de
qtawesome antes, y dentro de `interface_fonts()` la letra de la aplicación es Segoe UI y una tabla
holgada no se corta; después, la fuente de iconos sigue y lo añadido no. Con la 0.2.4 falla (la
letra de la aplicación no es Segoe UI).

**Validación** (2026-12-19, rama `dev/009-letras-con-fuentes-de-iconos`, Windows, `.venv` del
repositorio, `ogr_core` 0.2.12): la suite entera, sin filtrar y sin fugas, **699 casos y 699 en
verde**. OGR SupraBlock (`main` aae508a, exportado sin git porque su copia de trabajo tenía cambios
de otra sesión), con este árbol por delante en el `PYTHONPATH`: la corrida en serie de los 25
archivos que daba el fallo, **216 en verde y ninguno en rojo**; un archivo que solo construye un
icono delante de `test_columns.py`, en verde.

Antes de etiquetar la `v0.2.5`, contra el árbol que se etiqueta: la suite entera, **699 de 699**,
sin fugas; **OGR-CoreBlock** (`8af9b59`, su `main`, el único programa de `docs/consumidores.md` que
la va a fijar, en su `[gui]`), con `--jobs` por defecto (8 procesos) y las 35 de tiempos al final,
**1280 de 1280**. CI de la [PR #16](https://github.com/samuelsl27/OGR-GUI/pull/16): en verde en
Linux, Windows y macOS y la licencia.

## Dudas abiertas

Ninguna. Lo que la petición dejaba abierto («conviene que la cabecera de dos líneas y el reparto
sean opcionales») está en RF-6 y RF-12.
