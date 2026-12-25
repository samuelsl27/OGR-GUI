# Spec 019 — Más paletas, el intervalo por su tamaño y una tabla de colores propia

> Estado: implementada en la rama `dev/019-paletas-intervalo-y-tabla-propia`; pendiente del visto bueno de la propietaria

## Contexto y objetivo

Lo pide OGR SupraBlock (su R02-28, 2026-12-24) para el diálogo «Contour Options...», que usan todos los programas. Hoy hay
siete paletas; el ingeniero solo puede dar el número de intervalos, y no puede usar los colores de su empresa ni los de otro
informe. Quien lee tensiones quiere bandas de 50 kPa, no ocho bandas de 43.75.

## Usuarios / actores

- El ingeniero que dibuja contornos en OGR SupraBlock, OGR InfraBlock u OGR FEM2D.
- Los programas, que guardan los ajustes y dibujan con ellos.

## Historias de usuario

- H1: Como ingeniero quiero una paleta de uso común en publicaciones, legible en gris y con daltonismo.
- H2: Como ingeniero quiero decir cuánto mide cada banda, para que sus límites sean números redondos.
- H3: Como ingeniero quiero mis propios colores, con nombre, y que se guarden con el proyecto.

## Requisitos funcionales (EARS)

Paletas:

- **RF-1**: EL SISTEMA ofrecerá las paletas Turbo, Magma, Plasma, Cividis y Batlow con los 256 colores que publican sus autores.
- **RF-2**: EL SISTEMA llevará la fuente y la licencia de cada tabla en el repositorio y en el paquete instalado.

Intervalo por su tamaño:

- **RF-3**: DONDE se dé un tamaño de intervalo, EL SISTEMA dibujará (máximo − mínimo) / tamaño bandas, redondeado hacia arriba.
- **RF-4**: SI la división es exacta salvo el error de coma flotante, ENTONCES EL SISTEMA no añadirá una banda.
- **RF-5**: DONDE se dé un tamaño y la división no sea exacta, EL SISTEMA dará a la última banda el mismo tamaño que a las
  demás y subirá el máximo hasta su final.
- **RF-6**: CUANDO el rango se ajuste a los resultados, EL SISTEMA recalculará el número de bandas con el tamaño dado.
- **RF-7**: SI el tamaño no es un número finito mayor que cero, ENTONCES EL SISTEMA usará el número de intervalos.
- **RF-8**: SI el tamaño da más de 256 bandas, ENTONCES EL SISTEMA usará el menor múltiplo entero del tamaño que dé 256 o menos.
- **RF-9**: EL SISTEMA dirá en el diálogo cuántos intervalos salen, de qué tamaño y dónde acaba la escala, o que dependerán de
  los resultados si el rango es automático y no los tiene.

Tabla propia:

- **RF-10**: DONDE se elija la tabla propia, EL SISTEMA dibujará con sus colores, del valor menor al mayor, interpolados o uno
  por banda, según se elija.
- **RF-11**: DONDE la tabla dé un color por banda y falten colores, EL SISTEMA dará el último a las bandas que faltan y lo dirá
  en el diálogo; los que sobren no se usan.
- **RF-12**: EL SISTEMA permitirá en el diálogo poner nombre a la tabla y añadir, quitar, ordenar y cambiar sus colores, con el
  selector de color y escribiendo `#rrggbb`.
- **RF-13**: CUANDO se elija la tabla propia por primera vez, EL SISTEMA la empezará con los colores de la paleta que había.
- **RF-14**: SI la tabla guardada no tiene colores válidos, ENTONCES EL SISTEMA dibujará con la paleta por defecto.

Todo:

- **RF-15**: EL SISTEMA guardará lo nuevo con los ajustes de contorno, en valores simples de JSON, y lo recuperará igual.
- **RF-16**: EL SISTEMA leerá lo guardado hasta la 0.2.10 y lo dibujará igual; ningún valor por defecto cambia.
- **RF-17**: EL SISTEMA pintará la leyenda con los mismos colores y límites que el dibujo en todos los casos anteriores.

## Requisitos no funcionales

Linux, Windows y macOS; inglés y español; los dos temas. El motor de contornos, sin Qt. Ninguna dependencia nueva.

## Diseño

- **D-4**: lo que no aplica (el número con un tamaño, la tabla con otra paleta) se ve deshabilitado, con su porqué.
- **D-7**: el diálogo dice dónde acaba la escala; un color mal escrito no entra, y se dice.
- **D-10**: el diálogo cabe en 1366×728 en español; Magma, Plasma, Cividis y Batlow crecen en luminosidad.
- **D-12**: la leyenda sale de la misma función que el dibujo.

## Qué cambia para los programas

Compatible, tercer número: **0.2.11**. Los ajustes guardados llevan cuatro campos más. Un programa que ponga los límites a mano
en unos ajustes con tamaño tiene que pedir el recálculo; hoy, OGR FEM2D (changelog, §4).

## Casos límite

- Tamaño mayor que el rango: una banda.
- Rango vacío o invertido, con un tamaño: una banda desde el mínimo.
- Gradiente continuo: no hay bandas. El tamaño fija las marcas de la leyenda y los colores se interpolan siempre.
- Invertir los colores invierte también la tabla propia.
- Un programa con una versión anterior lee los ajustes nuevos: ignora los campos y dibuja la tabla propia con la paleta por
  defecto.

## Fuera de alcance

- Guardar tablas propias para otros proyectos, importarlas o exportarlas.
- Colores en posiciones desiguales, o límites de banda uno a uno.
- Cambiar los seis puntos de color de «Viridis» por su tabla entera: cambiaría lo ya dibujado.

## Criterios de finalización

- Todos los RF con su test y la suite entera en verde en las tres plataformas.
- Las suites de OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock contra este árbol, y los tests de contornos de OGR FEM2D, que
  no va a fijar esta versión todavía.
- La lista de diseño marcada y las capturas miradas.

## Dudas abiertas

Ninguna. Decisiones que confirma la propietaria con su visto bueno: RF-5 (el máximo sube), RF-8 (256 bandas) y RF-11.

## Validación

2026-12-25, en la rama `dev/019-paletas-intervalo-y-tabla-propia`, sin publicar: falta la CI en las tres plataformas. Suite
entera sin filtrar, en serie: 881 de 881, sin fugas. Los tests son de `test_palettes_v0211.py` (P), `test_interval_size_v0211.py`
(I) y `test_colour_table_v0211.py` (T), todos en verde.

| RF | Test que lo cubre |
|---|---|
| RF-1 | P `TestTheTables` |
| RF-2 | P `TestTheLicences`; la rueda construida lleva `LICENSE-PALETTES.txt` (mirado a mano) |
| RF-3, RF-5 | I `test_the_rest_round_up_and_the_maximum_follows`, T `test_the_size_moves_the_settings_and_the_drawing` |
| RF-4 | I `test_exact_divisions_add_no_band`, `test_applying_it_again_changes_nothing` |
| RF-6 | I `test_fitting_works_the_number_out_again`, T `test_an_automatic_range_follows_the_size` |
| RF-7 | I `test_what_is_not_a_size_is_by_number` |
| RF-8 | I `test_a_size_too_small`, T `test_back_to_the_number` |
| RF-9 | T `test_the_size_moves_the_settings_and_the_drawing`, `test_an_automatic_range_with_no_results_here` |
| RF-10 | T `test_one_colour_per_band`, `test_blended`, `test_reversed`, `test_smooth_blends_either_way` |
| RF-11 | T `test_missing_colours_repeat_the_last_and_spare_ones_wait`, `test_it_says_when_the_colours_are_not_as_many` |
| RF-12 | T `test_every_control_moves_the_settings`, `test_a_colour_picked`, `test_a_colour_badly_written_does_not_go_in` |
| RF-13 | T `test_it_starts_as_the_palette_there_was` |
| RF-14 | T `test_no_valid_table_draws_the_default_palette` |
| RF-15 | I `test_everything_survives_json`, T `test_opened_and_accepted_it_is_the_same` |
| RF-16 | I `TestWhatWasSaved`, contra lo que dibuja la 0.2.10 |
| RF-17 | I `test_the_legend_paints_those_bands`, T `test_one_colour_per_band`, `test_blended`; la tabla de colores de la vista 3D de OGR-CoreBlock, comparada a mano con las bandas |

Lista de diseño:

- [x] No importa el núcleo ni ningún programa; el motor, sin Qt.
- [x] Sus textos pasan por `tr()` y tienen su español.
- [x] Ningún color propio del diálogo: los que se ven son los de la paleta. Mirado en los dos temas, en español, en Windows.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado.
- [x] Título y bloques con título; cada campo, con su etiqueta y su validación.
- [x] `QDialogButtonBox`; Esc cierra sin aplicar. El botón principal sigue siendo «OK», como en la 0.2.10.
- [x] Cabe en 1366×728 en español: `TestItFits`.
- [x] Cada control mueve lo que se devuelve. «Restaurar» vuelve a los valores de partida; la tabla propia deja de usarse, pero no
  se borra.
- [x] Lo deshabilitado dice por qué. Excepción: «Subir» y «Bajar» en los extremos de la lista.
- [x] La leyenda, con los colores y límites del dibujo.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.11.md`, §5.
