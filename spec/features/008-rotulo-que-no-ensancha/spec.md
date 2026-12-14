# Spec 008 — Un rótulo de la barra que no ensancha la ventana

> Estado: hecha (2026-12-14, v0.2.2). Aprobada el 2026-12-14. La propietaria aprobó la spec, el
> plan y las tareas, y después que se hicieran todas las tareas sin parar en cada puerta.

## Contexto y objetivo

`ElidingStatusBar` corta con «…» su mensaje temporal, pero no lo que un programa pone a la derecha
de la barra como permanente. Un rótulo corriente pide su texto entero como ancho mínimo, y la suma
de los permanentes es el ancho mínimo de la ventana. Lo avisa la sesión de OGR SupraBlock el
2026-12-14 (`Block/Promps/2026_12_14_suprablock_avisa_ogr_gui_y_coreblock_barra_que_ensancha_y_procesos_huerfanos.md`,
defecto R01-36 de su revisión 01, el más grave: el programa se cerraba solo y perdía el trabajo).
Su barra juntaba los avisos del vuelco, uno por muestra de un análisis probabilista. Con 10 000
muestras la ventana pedía 2 247 240 px de ancho. Windows no pudo crear la superficie
(`CreateDIBSection failed`) y el proceso abortó (0xC0000409). Con cinco juntas, sin probabilista,
ya pedía 3 084 px. Pasa lo mismo con cualquier rótulo largo: el nombre de un filtro, las ayudas de
datos en «Máximo», un FS con su nota.

El defecto se ha reproducido en `ogr_ui` (2026-12-14, sin pantalla). Una ventana con
`ElidingStatusBar` y un rótulo permanente pide de ancho mínimo 230 px con 10 caracteres, 12 062 px
con 1 000 y 1 200 158 px con 100 000. Si solo se fija el ancho mínimo del rótulo, como hace
SupraBlock, el mínimo de la ventana se queda en 66 px, pero su tamaño preferido sigue en 524 311 px
con 10 000 avisos. Eso agranda la ventana por otro camino: cuando se ajusta a su contenido.

SupraBlock ya lo ha arreglado con un rótulo suyo. Lo necesita también OGR InfraBlock, que tiene la
misma barra, y lo puede necesitar cualquier programa: entra en `ogr_ui` y se mueve, no se copia.
SupraBlock no depende del cambio para seguir. Cuando llegue en una etiqueta, quita su copia.

## Usuarios / actores

- El programa que pone en la barra de estado un rótulo cuyo texto puede crecer sin límite (OGR
  SupraBlock y OGR InfraBlock, por el `[gui]` de OGR-CoreBlock; cualquier otro que lo quiera).
- El ingeniero que usa ese programa: ve el principio del texto, puede leerlo entero, y la ventana
  no se ensancha ni se cae por un texto largo.

## Historias de usuario

- H1: Como ingeniero quiero que un texto largo de la barra no ensanche la ventana ni la cierre, para
  no perder el trabajo.
- H2: Como ingeniero quiero leer entero lo que la barra enseña cortado, para no perder el aviso.
- H3: Como programa quiero un rótulo que se usa como uno corriente, para cambiar el mío por este
  sin rehacer cómo le doy el texto, el color o la ayuda.

## Requisitos funcionales (EARS)

- **RF-1** (ubicuo): EL SISTEMA dará un rótulo de una línea que el programa usa como uno
  corriente: le da un texto, lo cambia, lo lee, le pone una ayuda emergente y un estilo.
- **RF-2** (ubicuo): EL SISTEMA hará que el ancho mínimo del rótulo sea el de 6 caracteres medios
  de su letra, sea cual sea su texto.
- **RF-3** (ubicuo): EL SISTEMA hará que el ancho preferido del rótulo sea el de su texto entero,
  hasta un máximo de 60 caracteres medios de su letra.
- **RF-4** (ubicuo): EL SISTEMA hará que el alto del rótulo sea el de una línea de su letra, sea
  cual sea su texto.
- **RF-5** (evento): CUANDO el programa cambie el texto del rótulo, EL SISTEMA no cambiará el ancho
  mínimo ni el tamaño de la ventana que lo contiene.
- **RF-6** (no deseado): SI el texto no cabe en el ancho que tiene el rótulo, ENTONCES EL SISTEMA
  enseñará todo lo que quepa desde el principio, terminado en «…».
- **RF-7** (evento): CUANDO cambien el texto, el ancho o la letra del rótulo, EL SISTEMA volverá a
  cortar el texto con lo que haya entonces, y lo enseñará entero si ya cabe.
- **RF-8** (estado): MIENTRAS el texto se vea cortado, la ayuda emergente del rótulo dará el texto
  entero y, debajo, la ayuda que le haya puesto el programa, si le puso alguna.
- **RF-9** (estado): MIENTRAS el texto se vea entero, la ayuda emergente del rótulo será la que le
  haya puesto el programa, o ninguna.
- **RF-10** (evento): CUANDO el programa lea el texto del rótulo, EL SISTEMA le devolverá
  exactamente el que le dio, con sus marcas y sus saltos de línea, se vea cortado o no.
- **RF-11** (no deseado): SI el texto tiene saltos de línea, ENTONCES EL SISTEMA lo enseñará en una
  sola línea, con « · » en el lugar de cada salto. La ayuda emergente conserva los saltos.
- **RF-12** (no deseado): SI el texto tiene marcas de formato (como `<b>FS 1.05</b>`), ENTONCES EL
  SISTEMA enseñará el texto sin ellas («FS 1.05»), en el rótulo y en la ayuda emergente. Un texto
  tiene marcas cuando un rótulo corriente lo pintaría con formato.
- **RF-13** (ubicuo): EL SISTEMA pintará el rótulo con el color y la letra que le den el tema y su
  hoja de estilo, igual que a un rótulo corriente. Por ejemplo, un aviso en el color `warning` sigue
  en ese color.
- **RF-14** (ubicuo): EL SISTEMA dará al rótulo como nombre accesible su texto entero sin marcas,
  salvo que el programa le dé otro.
- **RF-15** (no deseado): SI el texto entero de la ayuda emergente de RF-8 tiene más de 20 líneas
  o una línea más ancha que la pantalla, ENTONCES EL SISTEMA dará en ella sus primeras 20 líneas,
  cada una cortada con «…» al ancho de la pantalla en la que está el rótulo, y, si quedan más, una
  línea más con «…»; debajo, la ayuda del programa, entera.

## Requisitos no funcionales

- **Rendimiento**: con un texto de 1 000 000 de caracteres, darlo al rótulo y que se pinte cortado
  tarda menos de 400 ms (D-5, el umbral de Doherty). SupraBlock llegó a unos 300 000.
- **Plataformas**: Linux, Windows y macOS, en la CI.
- **Idiomas**: el rótulo no tiene textos suyos. El texto lo da y lo traduce el programa; «…» y « · »
  son signos, no textos.
- **Temas**: claro y oscuro, sin colores propios.
- **Capas**: sin el núcleo ni ningún programa.

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-1**: se usa como un rótulo corriente, con el mismo texto, ayuda y estilo (RF-1, RF-10,
  RF-13).
- **D-2**: no tiene color propio; lo pintan el tema y la hoja de estilo (RF-13).
- **D-6**: el texto es del programa, que lo traduce; el rótulo no añade ninguno.
- **D-10**: los anchos se miden en caracteres de su letra, así que crecen con la letra grande del
  sistema (RF-2, RF-3, RF-7); el lector de pantalla lee el texto entero (RF-14).
- La decisión de la suite «la barra de estado corta con «…» lo que no cabe y lo da entero en su
  *tooltip*» (D325, D355), que hoy cumple solo el mensaje, llega a lo permanente (RF-6, RF-8).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [x] No importa el núcleo ni ningún programa; lo que es de un programa llega como argumento
      (`test_layering_v010`; el texto, la ayuda y el estilo los da el programa).
- [x] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; ningún texto queda fuera del
      censo (`testing/texts`) sin una excepción con su porqué. No tiene textos suyos: «…» y « · »
      son signos, y el censo no cambia.
- [x] Sus colores salen de `theme_color()`; probada en los dos temas. No tiene colores suyos: pinta
      con la paleta y la hoja que le dan; `warning` medido en los píxeles en los dos temas.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).

**Barra de estado, leyenda, gráfico**
- [x] El color nunca va solo; la leyenda lleva números, unidad y lo que representa. No aplica: el
      rótulo no usa el color; el que pone el programa va siempre con su texto.
- [x] Lo que no cabe se corta con «…» y se puede leer entero: en la ayuda, hasta 20 líneas (RF-15);
      el resto, en `text()` y donde el programa lo ofrezca.
- [x] Un gráfico informativo es no modal. No aplica: no es un gráfico.

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.2). Nada de lo que hay cambia. La pieza es nueva, y un
programa que no la usa no nota nada.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la etiqueta que la traiga.
- **OGR SupraBlock**: con la etiqueta siguiente de OGR-CoreBlock, cambia su `StatusLabel` por el
  rótulo de `ogr_ui` y quita su copia. `NotesLabel` («N avisos», pulsable) se queda en SupraBlock;
  puede apoyarse en el rótulo de `ogr_ui`.
- **OGR InfraBlock**: lo mismo con los rótulos de su barra que crecen
  (`ogr_infrablock/gui/main_window.py`).
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada. Lo pueden usar en cualquier rótulo de su barra cuyo
  texto crezca.

## Casos límite

- Texto vacío: no enseña nada, no tiene ayuda emergente propia y mide lo mismo de mínimo.
- Un texto que cabe justo: se ve entero, sin «…» y sin el texto en la ayuda.
- La barra le deja menos de 6 caracteres (otro permanente más ancho, una ventana estrecha): enseña
  lo que quepa con «…»; si no cabe ni eso, solo «…».
- Un texto que es solo marcas (`<b></b>`): se trata como vacío.
- Un texto con «<» que no es formato («a < b»): se ve tal cual (RF-12: un rótulo corriente tampoco
  lo pinta con formato).
- Saltos seguidos o al final («a\n\nb\n»): un solo « · » por cada tanda de saltos dentro del texto,
  y ninguno al principio ni al final («a · b»).
- El programa cambia su ayuda emergente mientras el texto se ve cortado: la ayuda pasa a ser el
  texto entero y, debajo, la nueva.
- Cambia el tema o el tamaño de letra: el mínimo, el preferido y el corte se recalculan (RF-7).
- El rótulo, puesto como permanente en `ElidingStatusBar`: el mensaje temporal sigue cortándose
  donde empieza el rótulo.
- Un texto de 1 000 000 de caracteres: dentro del tiempo de los requisitos no funcionales; su
  ayuda emergente, con el límite de RF-15.
- Un texto de 20 líneas justas, cada una más estrecha que la pantalla: la ayuda lo da entero, sin
  la línea «…».

## Fuera de alcance

- `NotesLabel` y su «N avisos» pulsable: se queda en SupraBlock. Si InfraBlock lo necesita igual,
  se mueve aquí en otra spec.
- Que `ElidingStatusBar` limite el ancho de todo lo que se le añade como permanente: cambiaría cómo
  se dimensiona lo que ya está en la barra de cada programa.
- Cambiar los rótulos que la barra ya trae (SNAP, GRID, ORTHO, OSNAP, las coordenadas, «Enter X,Y:»,
  `StatusIndicators` de la leyenda): sus textos son cortos y fijos.
- Formato dentro del rótulo (negrita, colores por palabras), enlaces, varias líneas, texto
  seleccionable.
- Los procesos de cálculo que sobreviven a un programa que termina de golpe (punto 2 del mismo
  aviso): son de OGR-CoreBlock; `ogr_ui` no lanza procesos.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- Un test en el que un texto de 1 000 000 de caracteres no cambia el ancho mínimo de la ventana ni
  su tamaño preferido.
- La lista de diseño marcada.
- El changelog de la 0.2.2 dice qué se encontró (las cifras de arriba) y qué tiene que cambiar cada
  programa; `docs/consumidores.md` al día.

## Validación

2026-12-14, en la rama `dev/008-rotulo-que-no-ensancha` (Windows, PySide6 del `.venv`). La suite
entera, sin filtrar y sin fugas, da **639 casos y 639 en verde**, en serie y con `--jobs 4`. Los
tests son los 35 casos de `tests/test_status_label_v022.py`. Cada clase se vio en rojo antes del
código, menos las de color (`TestItIsPaintedLikeALabel`), que comprueban que el rótulo sigue
pintando como un `QLabel` y pasan también con el de partida.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheSizesOfTheLabel.test_it_is_a_label`; `TestTheText.test_the_text_is_what_was_given_cut_or_not` | verde |
| RF-2 | `TestTheSizesOfTheLabel.test_the_minimum_is_six_average_characters_and_one_line`; `TestTheWindowDoesNotGrow.test_ten_characters_or_a_million_give_the_same_minimum` | verde |
| RF-3 | `TestTheSizesOfTheLabel.test_the_preferred_width_is_the_text_up_to_sixty`, `test_a_short_text_prefers_the_minimum`; `TestTheWindowDoesNotGrow.test_a_window_fitted_to_its_content_stops_at_the_cap` | verde |
| RF-4 | `TestTheSizesOfTheLabel.test_the_minimum_is_six_average_characters_and_one_line`, `test_line_breaks_are_measured_on_one_line` | verde |
| RF-5 | `TestTheWindowDoesNotGrow` (sus cuatro casos, con el control de un `QLabel` corriente) | verde |
| RF-6 | `TestWhatDoesNotFitIsCut.test_a_long_text_starts_as_the_whole_and_ends_in_an_ellipsis`, `test_spanish_letters_are_never_split`, `test_less_room_than_six_characters`, `test_an_empty_text_shows_nothing` | verde |
| RF-7 | `TestWhatDoesNotFitIsCut.test_a_wider_label_shows_more_and_then_all`, `test_a_new_text_or_a_larger_font_is_cut_again`; `TestTheSizesOfTheLabel.test_a_larger_font_widens_both_with_it`, `test_a_change_not_made_through_python_is_seen` | verde |
| RF-8 | `TestTheTooltip.test_cut_and_no_tooltip_of_its_own`, `test_cut_and_a_tooltip_of_its_own_under_it`, `test_marks_of_the_program_stay_and_the_text_is_escaped`, `test_a_real_tooltip_event_shows_it_and_whole_the_programs` | verde |
| RF-9 | `TestTheTooltip.test_whole_it_is_the_programs_or_none`, `test_a_real_tooltip_event_shows_it_and_whole_the_programs` | verde |
| RF-10 | `TestTheText.test_the_text_is_what_was_given_cut_or_not` | verde |
| RF-11 | `TestTheText.test_runs_of_breaks_are_one_dot_and_none_at_the_ends`; `TestTheSizesOfTheLabel.test_line_breaks_are_measured_on_one_line`; `TestTheTooltip.test_twenty_lines_and_then_an_ellipsis` (la ayuda conserva los saltos) | verde |
| RF-12 | `TestTheText.test_marks_are_taken_out`, `test_the_format_of_the_label_decides_as_in_a_plain_one`, `test_the_sizes_are_those_of_the_text_without_marks` | verde |
| RF-13 | `TestItIsPaintedLikeALabel.test_the_warning_colour_of_each_theme`, `test_a_disabled_label_paints_with_the_disabled_colours` | verde |
| RF-14 | `TestTheText.test_a_screen_reader_reads_the_whole_text_without_marks` | verde |
| RF-15 | `TestTheTooltip.test_twenty_lines_and_then_an_ellipsis`, `test_a_line_wider_than_the_screen_is_cut` | verde |
| NF rendimiento | `TestAMillionCharacters.test_given_and_painted_within_the_threshold` | verde |
| Caso límite: la barra | `TestItIsPaintedLikeALabel.test_the_bar_still_cuts_its_message_where_the_label_begins` | verde |

**La lista de diseño** está marcada arriba, mirando la pieza. Hay capturas sin pantalla
(`QT_QPA_FONTDIR=C:/Windows/Fonts`) en los dos temas, de una `OgrStatusBar` de 1366 px con 10 000
avisos de vuelco en un rótulo de color `warning` con su ayuda propia:
- La ventana pide 642 px de mínimo, los de la barra de serie.
- El rótulo enseña «Bloque 1 vuelca en la muestra 0 · Bloque 2 vuelca en la muestr…» al final de la
  barra.
- La ayuda da 20 líneas, «…» y, debajo, «Bloques que vuelcan».
- La ayuda toma la hoja del rótulo, como la de un `QLabel` corriente (Qt la hereda del widget): en
  el tema oscuro su texto sale en el color `warning`, legible sobre el fondo de la ayuda.

Ningún principio falla.

**Las suites de los programas que fijan `ogr-gui`**, contra este árbol (por delante en el
`PYTHONPATH`; `ogr_ui` 0.2.2.dev0 desde `GUI/OGR-GUI`):

- **OGR FEM2D** (`44630ec`), con `--jobs 4`: 2401 casos, 2400 en verde. Falla
  `test_the_installed_one`, como tiene que fallar contra otro árbol (fija la v0.2.0).
- **OGR-CoreBlock** (`eb7d01f`): 1205 casos, 1205 en verde, sus `test_ui_*` incluidos.

**CI** de la [PR #12](https://github.com/samuelsl27/OGR-GUI/pull/12): la propietaria decidió fusionar
sin esperarla (2026-12-14), con la suite entera en verde aquí y las de los dos programas. Terminó
después, sobre el commit `925adfd` (el de la etiqueta), en verde en Linux y Windows (Python 3.11,
3.12 y 3.13), en macOS (3.12) y la licencia.

## Dudas abiertas

Ninguna. La que quedaba la resolvió la propietaria el 2026-12-14: con un texto enorme (los 10 000
avisos de SupraBlock), la ayuda emergente con el texto entero ocupaba más que la pantalla; se limita
a 20 líneas y al ancho de la pantalla (RF-15). Quien tenga textos así ofrece otro sitio donde
leerlos enteros, como el «N avisos» pulsable de SupraBlock, y `text()` los sigue dando enteros
(RF-10).
