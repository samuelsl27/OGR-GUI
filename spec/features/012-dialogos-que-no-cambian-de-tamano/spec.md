# Spec 012 — Diálogos que no cambian de tamaño cuando cambia su contenido

> Estado: hecha (2026-12-20, v0.2.6). Aprobada el 2026-12-20. La propietaria aprobó la spec y que el plan, las tareas, la implementación y la
> versión sigan sin parar en cada puerta, salvo que algo choque con la spec o con una regla.

## Contexto y objetivo

OGR SupraBlock lo pide el 2026-12-19 (`Block/Promps/2026_12_19_suprablock_pide_ogr_gui_y_coreblock_dialogos_que_no_cambian_de_alto.md`,
punto 1; R01-39 de su revisión 01, «los diálogos cambian de alto y el botón OK se mueve», prioridad baja: defecto de
uso), con copia a OGR InfraBlock, que el 2026-12-20 añade dos cosas al final del mismo archivo (su R01-27). El punto 2
de la petición es de OGR-CoreBlock (`EditorDialog`) y espera a la etiqueta que traiga esto. Es blanda: los dos
programas lo arreglan con una copia local (`ogr_suprablock/gui/steady_dialogs.py`, en su `main` desde `e35e3c6`, y
`ogr_infrablock/gui/steady_dialogs.py`, sin commit), que quitan cuando llegue.

Un diálogo de Qt toma como mínimo el de su contenido y, si ese mínimo pasa de su tamaño, crece. Cuando aparece una
fila, una nota o la razón roja de un dato no válido, el diálogo se alarga o se ensancha y OK se mueve bajo el puntero:
el clic cae fuera y lo tecleado después va al diálogo. `open_at_content_size` pone el contenido directamente en el
diseño, y `hold_wrapped_height` vuelve a subir el mínimo con cada recálculo, que es justo lo que aquí no se quiere.

Medido por SupraBlock el 2026-12-19 (OGR-CoreBlock `v0.1.19`, OGR-GUI 0.2.5, Segoe UI 9, sus 25 diálogos de edición):

| Caso | Antes |
|---|---|
| «Propiedades de bulón», al tamaño de apertura, «Cable» | +15 px de ancho: OK 15 px a la derecha |
| «Propiedades de bulón» encogido a su mínimo, «Definido por el usuario» | +156 px de alto |
| «Propiedades de junta» encogido a su mínimo, volver a Mohr-Coulomb | +140 px |
| «Geometría del talud» en su mínimo, un dato no válido | +6 px |

Medido por InfraBlock el 2026-12-20 (34 diálogos, offscreen): al tamaño de apertura cambiaban 11, más el analizador
de combinaciones: el motivo en rojo de un formulario (+18 px; +33 con dos líneas), la peor combinación y «Out of date»
del analizador (+30 y +20 px), «Grouted dowel» en «Bolt properties» (+23 px de ancho) y la pestaña «Joint
Properties» de «Input Data» (+172 px de ancho). Y dos cosas que la copia de SupraBlock no bastaba para arreglar:

- una página de pestañas que solo se mide al enseñarse: el editor de propiedades de junta de OGR-CoreBlock pide
  +449 px de ancho mínimo la primera vez que se enseña (OGR-CoreBlock lo confirma: +646 px offscreen); sin enseñar
  las páginas antes de medir, el diálogo abría estrecho y salía una barra horizontal al visitar la pestaña;
- un formulario corto sacaba la barra vertical con el primer motivo de una línea.

Lo que se pide es la pieza común en `ogr_ui.dialog_size`: una zona desplazable para el contenido de un diálogo y una
función que mete en ella un contenido ya puesto y fija el tamaño del diálogo la primera vez que se enseña.

## Usuarios / actores

- OGR-CoreBlock, que con la etiqueta que lo traiga mete el editor de `EditorDialog` en la zona (su punto 2).
- OGR SupraBlock y OGR InfraBlock, que lo reciben por la etiqueta de OGR-CoreBlock que fijan y lo llaman en sus
  propios diálogos («Configuración del proyecto»; `FormDialog`, «Input Data», el analizador de combinaciones,
  «Shotcrete Properties»).
- OGR FEM2D, OGR Slip2D y OGR Data, si lo adoptan.
- El ingeniero que cambia una opción de un diálogo y pulsa OK justo después.

## Historias de usuario

- H1: Como ingeniero quiero que OK siga donde estaba cuando aparece una fila, una nota o el motivo de un dato no
  válido, para que mi clic no caiga fuera.
- H2: Como ingeniero quiero que el diálogo abra con todo su contenido a la vista, sin barra, y no poder encogerlo
  hasta cortarlo.
- H3: Como ingeniero quiero que un diálogo con más contenido que mi pantalla abra dentro de ella y se desplace.
- H4: Como programa quiero dar esto a un diálogo que ya tengo con una llamada, sin rehacer su diseño, dejando el
  motivo y los botones fuera de lo que se desplaza.

## Requisitos funcionales (EARS)

**La zona desplazable**

- **RF-1** (estado): MIENTRAS el diálogo que la contiene no se haya enseñado, EL SISTEMA hará que la zona pida como
  mínimo lo que su contenido necesita para verse entero: de ancho, el mínimo del contenido más la barra vertical; de
  alto, el del contenido con su texto partido a ese ancho.
- **RF-2** (estado): MIENTRAS el diálogo no se haya enseñado, EL SISTEMA hará que la zona pida como tamaño preferido
  el preferido de su contenido más la barra vertical, sin el tope de 36 × 24 líneas que pone Qt a una zona
  desplazable.
- **RF-3** (no deseado): SI el contenido no puede encogerse por debajo de su tamaño preferido en un sentido, ENTONCES
  EL SISTEMA tomará en ese sentido el preferido como su mínimo para RF-1, como hace Qt al colocarlo.
- **RF-4** (evento): CUANDO el diálogo se enseñe por primera vez, EL SISTEMA hará que la zona se quede como mínimo con
  el ancho de RF-1 de ese momento y con un alto de 4 líneas de texto, o el de su contenido si es menor.
- **RF-5** (ubicuo): EL SISTEMA pintará la zona y su contenido con el fondo del diálogo, en los dos temas.
- **RF-6** (no deseado): SI, una vez enseñado el diálogo, el contenido necesita más sitio del que tiene la zona,
  ENTONCES EL SISTEMA sacará la barra de la zona en ese sentido y no agrandará el diálogo.

**El diálogo**

- **RF-7** (evento): CUANDO un programa dé un diálogo y un widget que ya está en su diseño, a cualquier profundidad,
  EL SISTEMA meterá el widget en una zona de RF-1 en el mismo sitio del diseño y con el mismo estiramiento, y le
  devolverá la zona; lo demás del diseño (el motivo, los botones) se queda fuera de ella.
- **RF-8** (no deseado): SI el widget no está en el diseño del diálogo, ENTONCES EL SISTEMA lanzará un error que lo
  diga, sin tocar el diálogo.
- **RF-9** (evento): CUANDO el diálogo se enseñe por primera vez, EL SISTEMA hará antes de medirlo los recálculos de
  diseño que estén pendientes.
- **RF-10** (evento): CUANDO el diálogo se enseñe por primera vez y su contenido tenga pestañas, EL SISTEMA, antes de
  medirlo, enseñará una vez cada página de cada grupo de pestañas, anidadas también, con el diálogo al tamaño con el
  que abrirá, y lo repetirá mientras el contenido crezca, 3 veces como mucho.
- **RF-11** (ubicuo): EL SISTEMA hará las visitas de RF-10 sin volver al bucle de eventos (no se pinta nada), sin que
  el programa reciba las señales de cambio de pestaña, y dejará en cada grupo la pestaña que tenía.
- **RF-12** (evento): CUANDO el diálogo se enseñe por primera vez, EL SISTEMA fijará su mínimo en el que pide entonces
  su diseño con la zona entera (RF-1), sin pasar del alto disponible de su pantalla, de modo que el diseño no lo vuelva
  a cambiar.
- **RF-13** (evento): CUANDO el diálogo se enseñe por primera vez, EL SISTEMA lo abrirá al tamaño que pide su
  contenido, no menor que el que dé el programa ni que el mínimo de RF-12, y no más alto que el área disponible de su
  pantalla.
- **RF-14** (opcional): DONDE el programa dé una o varias etiquetas que pueden aparecer después (el motivo de un dato
  no válido, una nota), EL SISTEMA sumará al alto de apertura, y no al mínimo, una línea de texto y el espacio del
  diseño por cada una que esté oculta o vacía al abrir.
- **RF-15** (estado): MIENTRAS el diálogo esté abierto, EL SISTEMA no cambiará su tamaño ni la posición de sus botones
  cuando cambie su contenido: una pestaña, una lista, una casilla, una opción, una fila que aparece o desaparece, una
  nota o el motivo de un dato no válido.
- **RF-16** (evento): CUANDO el usuario cambie el tamaño del diálogo, EL SISTEMA conservará el que dé mientras cambia
  el contenido, y no le dejará hacerlo menor que el mínimo de RF-12.
- **RF-17** (no deseado): SI el contenido es más alto que el área disponible de la pantalla, ENTONCES EL SISTEMA abrirá
  el diálogo dentro de ella, con la barra vertical de la zona.
- **RF-18** (evento): CUANDO el diálogo se oculte y se vuelva a enseñar, EL SISTEMA no volverá a medirlo: conservará su
  mínimo y su tamaño.
- **RF-19** (no deseado): SI el diálogo tiene además la guarda del alto del texto partido (`hold_wrapped_height`, que
  pone `open_at_content_size`), ENTONCES EL SISTEMA no dejará que esa guarda cambie el mínimo de RF-12.
- **RF-20** (ubicuo): EL SISTEMA dejará `open_at_content_size`, `hold_wrapped_height`, `WrappingCheckBox` y
  `VerticalScrollArea` como en la 0.2.5.
- **RF-21** (no deseado): SI el diálogo ya tiene una zona de RF-7, ENTONCES EL SISTEMA lanzará un error que lo diga,
  sin tocar el diálogo.

## Requisitos no funcionales

- Linux, Windows y macOS; inglés y español; los dos temas.
- Medido con la letra de la interfaz (`ogr_ui.testing.columns.interface_fonts`): sin ella, offscreen dibuja el texto
  con una fuente de iconos y los tamaños no dicen nada.
- Capas: sin el núcleo ni ningún programa (`test_layering_v010`); nada de un programa en el código (regla 10).
- No añade textos visibles (el error de RF-8 es para el programador).
- Ningún test abre un diálogo modal ni deja estado (regla 5).

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-11**: lo frecuente, en un sitio fijo: OK no se mueve bajo el puntero (RF-15, RF-16).
- **D-10**: el texto no se corta y el diálogo cabe en la pantalla, también con letra grande o en español: abre entero
  (RF-12, RF-13) y, si no cabe, se desplaza dentro de ella (RF-6, RF-17).
- **D-14**: el tamaño que da el usuario se respeta (RF-16).
- **D-1**: un diálogo que no cambia de tamaño solo, como en los programas de escritorio.

Lista de comprobación (se marca al validar):

**Toda pieza**
- [ ] No importa el núcleo ni ningún programa; el diálogo, el contenido, el tamaño de partida y las etiquetas de
      reserva los da el programa.
- [ ] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; no añade textos visibles.
- [ ] Sus colores salen de `theme_color()`; no tiene colores propios: el fondo es el del diálogo (RF-5), probada en
      los dos temas.
- [ ] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).

**Diálogo**
- [ ] Una ventana no cambia de tamaño mientras se usa (RF-15).
- [ ] Cabe en 1366×728 en español, sin cortar un botón ni una nota: lo que no cabe se desplaza, los botones y el
      motivo quedan a la vista (RF-7, RF-17).

**Y siempre**
- [ ] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.6). Lo de la 0.2.5 sigue igual (RF-20); la pieza nueva solo la nota quien
la llama.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la `v0.2.6` y hace el punto 2 de la petición:
  `EditorDialog` mete su editor en la zona con la función nueva, con el motivo como etiqueta de reserva (RF-14), y deja
  de llamar a `open_at_content_size`; `dialog.editor` sigue siendo el editor.
- **OGR SupraBlock**: con la etiqueta de OGR-CoreBlock que traiga el punto 2, borra `gui/steady_dialogs.py`, vuelve a
  `EditorDialog` y llama a la función de `ogr_ui` en «Configuración del proyecto». Su
  `tests/test_steady_dialogs_r01_39.py` se queda: mide lo que se ve.
- **OGR InfraBlock**: lo mismo; quita su `gui/steady_dialogs.py` y llama a la función en `FormDialog`, «Input Data»,
  el analizador de combinaciones, «Shotcrete Properties» y los `EditorDialog` que crea.
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada.

## Casos límite

- El contenido es él mismo un grupo de pestañas («Input Data» de InfraBlock), o las tiene dentro de otras (RF-10).
- Una página que pide más ancho la primera vez que se enseña (el editor de propiedades de junta, +449/+646 px) (RF-10).
- Unas pestañas que piden más justo después del evento de enseñarse (+120 px en «Propiedades de bulón») (RF-9).
- Un contenido sin pestañas: no se visita nada (RF-10).
- Un motivo de dos líneas en un diálogo que reservó una: la segunda la toma la zona, que se desplaza; OK no se mueve
  (RF-14, RF-15).
- Una fila de 600 px que aparece en el diálogo encogido a su mínimo: barra en la zona y OK en su sitio (RF-6, RF-15).
- Un contenido con texto partido: su alto se mide al ancho mínimo, donde tiene más líneas (RF-1).
- Un contenido más ancho que la pantalla: el diálogo toma el ancho de su contenido, como hoy con
  `open_at_content_size` y el mínimo del diseño (RF-13).
- Un diálogo sin pantalla asignada: no se limita a ninguna (RF-12, RF-13, RF-17).
- La función llamada dos veces sobre el mismo diálogo: una sola zona por diálogo, la segunda llamada es un error
  (RF-21; decisión de la propietaria del 2026-12-20: dos zonas fijarían cada una el mínimo del diálogo).

## Fuera de alcance

- `EditorDialog` y los diálogos de los programas: los cambia cada uno (arriba).
- Que el editor de propiedades de junta de OGR-CoreBlock dé su mínimo antes de enseñarse: es un cambio de su spec 016.
- Los diálogos de `ogr_ui` (enganche, contornos, preferencias, progreso): pasarlos a la zona es otra spec, que queda
  como candidata en `roadmap.md` (regla 12: no se arregla de paso).
- Recordar el tamaño de un diálogo entre una apertura y otra.
- Las notas largas en diálogos estrechos de `hold_wrapped_height` (candidata de `roadmap.md`): esta pieza limita su
  propio mínimo a la pantalla, pero no cambia esa guarda (RF-20).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- El criterio de las peticiones, sobre diálogos de prueba con pestañas, listas, casillas, opciones, texto partido y un
  motivo: el tamaño del diálogo y la posición de OK no cambian al recorrerlos, al tamaño de apertura y encogido a su
  mínimo, en inglés y en español; abre sin barra y no se puede hacer más pequeño que al abrir; una fila de 600 px que
  aparece en el diálogo encogido da una barra y OK no se mueve; un contenido más alto que la pantalla abre dentro de
  ella con la barra.
- Como evidencia y sin tocar sus repositorios: los tests de diálogos de OGR SupraBlock
  (`test_steady_dialogs_r01_39.py`) y de OGR InfraBlock (`test_steady_dialogs.py`) en verde con la pieza de `ogr_ui`
  en lugar de su copia.
- La suite entera de OGR-CoreBlock en verde contra este árbol.
- La lista de diseño marcada.
- El changelog de la versión dice qué se encontró y qué tiene que cambiar cada programa.

## Dudas abiertas

- Ninguna. La de una zona por diálogo o varias la resolvió la propietaria el 2026-12-20: una (RF-21).

## Validación

2026-12-20, en la rama `dev/012-013-dialogos-firmes-y-esquema-de-color` (Windows 11, PySide6 6.12.0 del `.venv`). La
suite entera, sin filtrar y sin fugas, da **730 casos y 730 en verde**, en serie y con `--jobs 4`; la de OGR-CoreBlock
(`06a73ba`, exportado a una carpeta temporal) contra este árbol, 1263 en verde y 8 en rojo, ninguno de `ogr_ui`: 2 por correr una copia exportada (sin git, `test_rule9::test_the_listing_uses_git_and_falls_back_to_the_tree`; la versión instalada, 0.1.21, frente a la exportada, 0.1.20, en `test_package`) y 6 de tiempos (`test_geometry_batches`, `test_strength_batches`, `test_ui_editors_timing`, `test_ui_stereonet_output`, `test_rule9`), que fallan igual con la `ogr-gui` 0.2.5 instalada corridos aparte en este PC. Los tests nuevos están en
`tests/test_steady_dialogs_v026.py` (24 casos), medidos con `interface_fonts`. Quitar la visita de las páginas, el paso
por `setMinimumSize(0, 0)` o la condición de RF-19 hace fallar los suyos (comprobado a mano).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheScrollArea.test_before_it_asks_for_the_whole_content` | verde |
| RF-2 | `TestTheScrollArea.test_its_hint_is_the_whole_content_with_no_cap` (con su control, una `QScrollArea`) | verde |
| RF-3 | `TestTheScrollArea.test_a_content_that_cannot_shrink_takes_its_hint` | verde |
| RF-4 | `TestTheScrollArea.test_frozen_it_keeps_the_width_and_asks_for_four_lines` | verde |
| RF-5 | `TestTheScrollArea.test_it_paints_with_the_dialog_background_in_both_themes` | verde |
| RF-6 | `TestSteadyDialogs.test_a_row_of_600_px_in_the_shrunk_dialog_scrolls` (las dos barras) | verde |
| RF-7 | `TestHoldButtons.test_it_takes_the_place_and_the_stretch_of_the_body` | verde |
| RF-8 | `TestHoldButtons.test_a_widget_not_in_the_layout_is_an_error_and_nothing_changes` | verde |
| RF-9 | `TestSteadyDialogs.test_what_grows_on_being_shown_is_measured` (una fila que pide 120 px más al enseñarse). Ese caso también pasa sin el vaciado previo: la medida invalida y activa el diseño; el vaciado se queda por lo que SupraBlock midió en «Propiedades de bulón», cuyo test pasa con la pieza (abajo) | verde |
| RF-10 | `TestTabPages.test_a_page_measured_only_once_shown_fits_at_opening`, `test_the_body_may_be_the_tabs_themselves`, `test_control_without_the_visit_the_page_widens_the_dialog` | verde |
| RF-11 | `TestTabPages.test_the_program_hears_no_visit_and_keeps_its_tab` | verde |
| RF-12 | `TestSteadyDialogs.test_it_opens_whole_and_cannot_be_made_smaller` | verde |
| RF-13 | `TestSteadyDialogs.test_at_least_what_the_program_gives`, `test_it_opens_whole_and_cannot_be_made_smaller` | verde |
| RF-14 | `TestSteadyDialogs.test_a_reason_of_one_line_brings_no_bar` (con su control) | verde |
| RF-15 | `TestSteadyDialogs.test_nothing_moves_in_english_and_in_spanish`, `test_control_opened_as_before_it_grows_and_ok_moves` | verde |
| RF-16 | `TestSteadyDialogs.test_the_size_the_user_gives_is_kept`, `test_it_opens_whole_and_cannot_be_made_smaller` | verde |
| RF-17 | `TestSteadyDialogs.test_a_content_taller_than_the_screen_opens_inside_it` | verde |
| RF-18 | `TestSteadyDialogs.test_shown_again_it_is_not_measured_again` | verde |
| RF-19 | `TestSteadyDialogs.test_the_hold_of_wrapped_text_does_not_lower_the_minimum` | verde |
| RF-20 | `TestSteadyDialogs.test_what_0_2_5_had_is_there_as_it_was`; `test_dialog_guards_v010`, sin cambios en lo que mide | verde |
| RF-21 | `TestHoldButtons.test_one_zone_per_dialog` | verde |

**La evidencia de los programas (T5).** Sin tocar sus repositorios: un `sitecustomize.py` en una carpeta temporal
sustituye el `hold_buttons` y la `SteadyScrollArea` de sus `steady_dialogs.py` por los de `ogr_ui` (con este árbol
delante en el `PYTHONPATH`), y un guion corre las funciones de su archivo de test en un proceso, con su `.venv`
(OGR-CoreBlock `v0.1.19`):

- OGR SupraBlock, `tests/test_steady_dialogs_r01_39.py`: **9 de 9** en verde; 85 aperturas pasaron por la pieza
  (81 `SteadyEditorDialog` y 4 «Configuración del proyecto»).
- OGR InfraBlock, `tests/test_steady_dialogs.py`: **7 de 7** en verde; 20 clases de diálogo pasaron por la pieza
  (`InputDataDialog`, el analizador, `FormDialog` y los formularios, `BoltPropertiesDialog`, `DistributionDialog`…).

**Lista de diseño:**

**Toda pieza**
- [x] No importa el núcleo ni ningún programa (`test_layering_v010`); el diálogo, el contenido, el tamaño de partida
      (0 × 0 por defecto) y las etiquetas de reserva los da el programa.
- [x] No añade textos visibles: el `ValueError` es para el programador; el censo de textos (`test_i18n_v010`), en verde.
- [x] No tiene colores propios: el fondo es el del diálogo, probado en los dos temas (RF-5).
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado: el runner no encuentra fugas; el idioma, la hoja, la
      paleta y el esquema vuelven a lo que eran.

**Diálogo**
- [x] Una ventana no cambia de tamaño mientras se usa (RF-15), en inglés y en español, abierto y encogido.
- [x] Lo que no cabe se desplaza; los botones y el motivo quedan fuera de la zona, a la vista (RF-7, RF-17).

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».
