# Spec 016 — La casilla numérica dice por qué rechaza, y lo que muestra es lo que vale

> Estado: hecha (2026-12-23, v0.2.8)

## Contexto y objetivo

Una casilla numérica de `ogr_ui` puede enseñar un número y valer otro, y se traga una coma sin decirlo. La
propietaria decidió el 2026-12-22 que la coma no entra **y que el programa lo dice**. Lo pide OGR Slip2D, que ya lo
tiene en sus versiones 0.1.592, 0.1.593, 0.1.594 y 0.1.597
(`Slip2D/referencias/_traspaso_ogr_gui_number_box.md`).

Repetido el 2026-12-23 en la v0.2.7 (`531885b`), tecla a tecla y luego Intro:

| Casilla | Se teclea | Se ve / vale antes de Intro | Se ve / vale tras Intro |
|---|---|---|---|
| 0–100, 2 decimales | `150` | 150 / **15** | 15.00 / 15, sin aviso |
| 0–100, 2 decimales | `1,2` | 12 / 12 | 12.00 / 12, sin aviso |
| 0–100, 2 decimales | `1.239` | 1.239 / 1.239 | 1.24 / **1.239** |
| 10–100, valor 20 | `5` | 5 / 20 | 20.00 / 20, sin aviso |
| científica, 3 decimales | `1.23456e3` | igual / 1234.56 | 1.235e+03 / **1234.56** |

Y lo que se encontró al repetirlo:

- los dos diálogos de `ogr_ui` cambian números al abrir y aceptar: en el de contornos, 0.123456 vuelve como 0.1235 y
  50 intervalos como 40; en el de enganche, una tolerancia de 150 vuelve como 100 y un espaciado de 0.00004 como 0.
  Con resultados de 1e-6 a 3e-6, «Fit to results» da el rango 0–0;
- en la casilla científica con 3 decimales, el programa pone 0.00012345 y queda 0. Ningún programa de la suite usa hoy
  ese modo (buscado en OGR FEM2D, OGR-CoreBlock, OGR SupraBlock, OGR InfraBlock y OGR Data);
- la regla de Slip2D para los decimales compara con una tolerancia que crece con el número: con 3 decimales,
  `123456789.0001` entra, se ve `123456789.000` y vale lo escrito;
- su regla para el rango decide el signo por el valor, y `-0` vale 0: en una casilla de −0.5 a −0.01, al teclear `-0.02`
  no entran los ceros y queda `-.2`, que vale −0.2.

## Usuarios / actores

- OGR-CoreBlock, OGR SupraBlock, OGR InfraBlock y OGR FEM2D, que usan la casilla; OGR Slip2D, cuando adopte el paquete.
- El ingeniero que escribe un número en un diálogo o en una tabla.

## Historias de usuario

- H1: Como ingeniero quiero que la casilla me diga por qué no entra una coma, para no calcular con 12 cuando escribí 1,2.
- H2: Como ingeniero quiero que el número que veo sea el que se usa, para fiarme de lo que acepto.
- H3: Como ingeniero quiero abrir un diálogo y aceptarlo sin que cambie ningún número que no he tocado.
- H4: Como programa quiero la misma regla en un número que se pide suelto y en las celdas de una tabla.

## Requisitos funcionales (EARS)

La coma:

- **RF-1** (no deseado): SI se teclea o se pega una coma en una casilla, ENTONCES EL SISTEMA no dejará entrar nada,
  conservará lo que había, lo comunicará al programa y enseñará junto a la casilla «The decimal mark is the point: write
  1.2, not 1,2.» / «El separador decimal es el punto: escribe 1.2, no 1,2.».

El rango y los decimales, en la casilla normal:

- **RF-2** (no deseado): SI una cifra saca el número del rango y ninguna cifra más puede devolverlo, ENTONCES EL SISTEMA
  no la dejará entrar y dirá el rango junto a la casilla.
- **RF-3** (ubicuo): EL SISTEMA dejará escribir un número fuera del rango que con más cifras puede entrar en él (`5` con
  un mínimo de 10, `-0` camino de `-0.3`).
- **RF-4** (no deseado): SI una cifra pasa de los decimales de la casilla, ENTONCES EL SISTEMA no la dejará entrar y dirá
  cuántos admite.

En la casilla científica:

- **RF-5** (no deseado): SI el número escrito tiene más cifras significativas que las que se muestran (los decimales más
  una), ENTONCES EL SISTEMA no dejará entrar la que sobra y dirá cuántas admite.
- **RF-6** (ubicuo): EL SISTEMA dejará escribir un número fuera del rango mientras un exponente pueda devolverlo a él
  (`4.54` de `4.54e-5`), y no dejará entrar el que ya lleva un exponente sin signo menos y se pasa (`1e3` con un máximo
  de 100), diciendo el rango.
- **RF-7** (evento): CUANDO el programa pone un valor, EL SISTEMA lo redondeará a lo que se muestra, salvo que quede en
  un extremo del rango, que se conserva exacto.

Al terminar:

- **RF-8** (evento): CUANDO se pulsa Intro sobre un número sin terminar o fuera del rango, EL SISTEMA lo corregirá, lo
  dejará seleccionado y no aceptará el diálogo; un segundo Intro sí lo acepta.
- **RF-9** (evento): CUANDO se corrige un número fuera del rango, con Intro o al salir de la casilla, EL SISTEMA dirá el
  rango. La casilla normal vuelve al último valor válido (RF-10 de la spec 005); la científica y la exacta toman el
  extremo más cercano.

Las piezas nuevas:

- **RF-10** (ubicuo): EL SISTEMA dará a los programas una forma de pedir un número suelto, con título, etiqueta, valor,
  rango y decimales, que cumpla las reglas de la casilla y que devuelva el número y si se aceptó; aceptado sin tocar,
  devuelve el valor recibido, exacto.
- **RF-11** (ubicuo): EL SISTEMA dará a las columnas de una tabla cuyos números son texto un editor en el que solo entra
  un número con punto, que dice la coma como la casilla y que se puede dejar vacío.
- **RF-12** (ubicuo): EL SISTEMA permitirá cargar un valor en una casilla, de decimales o de enteros, y recuperarlo
  exacto mientras no se edite; ensanchará el rango si el valor no cabe, y tomará por edición escribir en la casilla,
  también el mismo número que se veía.
- **RF-13** (ubicuo): EL SISTEMA dará una casilla exacta, que muestra el texto más corto que se lee como el mismo número,
  admite el exponente y sigue RF-6.
- **RF-14** (ubicuo): EL SISTEMA devolverá sin cambios, en los diálogos de contornos y de enganche, todo número que no se
  edite, y «Fit to results» usará el rango exacto de los resultados.

Compatibilidad:

- **RF-15** (ubicuo): EL SISTEMA conservará la forma de construir y usar la casilla de la 0.2.7 (prefijo, sufijo, texto
  especial, flechas) y no cambiará la configuración regional por defecto.
- **RF-16** (ubicuo): EL SISTEMA revisará en su censo de textos el título y la etiqueta de un número pedido suelto.

## Por qué entra la casilla exacta

La necesitan igual dos programas, que es la condición de `AGENTS.md`: OGR Slip2D, para los parámetros de resistencia, y
OGR FEM2D, cuyo `s` de Hoek-Brown (4.54e-5 en una roca de GSI 10) es una casilla de −1 a 1 con 6 decimales. Conservar el
valor sin tocar (RF-12) no basta: no deja verlo ni teclearlo.

## Requisitos no funcionales

- Inglés y español; máquinas configuradas para España, Estados Unidos y Alemania.
- Los avisos, en los dos temas. Las tres plataformas de la CI. Sin el núcleo ni ningún programa.

## Diseño

- **D-7, nunca silenciosas**: lo que no entra se dice junto a la casilla: la coma, el rango y también el decimal que
  sobra, que Slip2D no dice.
- **D-5, respuesta inmediata**: el aviso sale con la tecla, no al aceptar.
- **D-1, lo conocido primero**: lo que sobra no entra, como en una casilla de Qt.
- **D-6, el texto**: corto, y el mismo que en Slip2D donde ya existe.

Lista de comprobación (se marca al validar):

- [x] No importa el núcleo ni ningún programa.
- [x] Sus textos pasan por `tr()`, con su español; el censo no encuentra ninguno suelto.
- [x] Sus colores son los del tema; probada en los dos.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).
- [x] El diálogo que pide un número: título y etiqueta del programa, `QDialogButtonBox`, Esc cierra sin aplicar.
- [x] Cada control mueve lo que el diálogo devuelve (regla 7).
- [x] Ninguno de los patrones de «Lo que no se hace».

No aplica: iconos, acciones de menú, proceso largo.

## Qué cambia para los programas

**Compatible** (0.2.8): nada que cambiar para seguir funcionando. Lo que se nota: los avisos, lo que ya no entra e Intro.

- **OGR-CoreBlock**: sube la fijación de su `[gui]`.
- **OGR SupraBlock y OGR InfraBlock**: la reciben con la etiqueta de OGR-CoreBlock. SupraBlock cambia dos tests que
  teclean un número fuera del rango de su casilla (encontrado al validar).
- **OGR FEM2D** (fija la `v0.2.0`), cuando suba: el `s` de Hoek-Brown a la casilla exacta (hoy `4.54e-5` se puede teclear
  y en la normal, con máximo 1, dejaría de poderse), y el número que pide en Interpretar a la forma común.
- **OGR Slip2D y OGR Data**: nada; no lo usan.

## Casos límite

- `4.54e-5` en la casilla normal con máximo 1: no se puede teclear, porque el 4 se sale del rango. Para eso está la
  exacta.
- Un número con más decimales de los de la casilla que el exponente se llevaría (`1.23456e3` con 3): tampoco en la
  normal. Pegado entero, sí.
- Mientras se escribe un número aún no válido (`5` con mínimo 10; `150` en la científica con máximo 100), el valor es el
  último válido; se corrige con Intro o al salir.
- Una casilla con `setKeyboardTracking(False)` da su valor al terminar, como en Qt.
- `15.0000` en una casilla de 2 decimales entra: los ceros no cambian el número.
- Subir y bajar con las flechas hasta el número que se veía devuelve el valor cargado.
- Un número pedido suelto cuyo valor de partida está fuera del rango empieza en el extremo más cercano, como en Qt.

## Fuera de alcance

- Cambiar los programas. La entrada X,Y de la barra de estado (specs 004, 006 y 014).
- La tecla decimal del teclado numérico que escribe una coma: es una coma, y se dice.

## Criterios de finalización

- Todos los RF con su test en verde, cada test nuevo visto fallar en la 0.2.7, y la suite entera en verde en las tres
  plataformas de la CI.
- La lista de diseño marcada; el changelog, `docs/consumidores.md` y `roadmap.md` al día.

## Dudas abiertas

- Ninguna.

## Validación

2026-12-23, en la rama `dev/016-casilla-que-dice-lo-que-vale`. Suite entera sin filtrar: 820 de 820, sin
fugas, en cuatro procesos aquí y en serie en la CI (corregido con la 0.2.9: decía «en serie»). Los tests son de `tests/test_number_box_v028.py`, salvo los que dicen otra cosa (`KV` es
`tests/test_keep_values_v028.py`).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheComma` (4) | verde |
| RF-2 | `TestWhatIsShownIsWhatIsUsed.test_a_figure_past_the_range_does_not_go_in`, `test_on_the_negative_side`, `test_the_range_is_said_in_spanish`, `test_a_number_no_float_holds_does_not_go_in` | verde |
| RF-3 | `TestWhatIsShownIsWhatIsUsed.test_what_can_still_get_into_the_range_goes_in` | verde |
| RF-4 | `TestWhatIsShownIsWhatIsUsed.test_nor_a_decimal_it_does_not_show`, `test_also_with_a_large_number`, `test_every_number_of_its_decimals_goes_in` | verde |
| RF-5 | `TestScientific.test_no_more_figures_than_it_shows` | verde |
| RF-6 | `TestScientific.test_an_exponent_can_bring_it_into_the_range`, `test_not_once_the_exponent_takes_it_further` | verde |
| RF-7 | `TestScientific.test_what_the_program_sets_is_what_is_shown`, `test_an_end_of_the_range_is_kept_exactly`, `test_the_arrows` | verde |
| RF-8 | `TestEnter.test_out_of_the_range_it_puts_it_right_and_stays`, `test_not_finished_the_same_and_no_range_is_said` | verde |
| RF-9 | `TestEnter.test_scientific_takes_the_nearest_end`, `test_leaving_the_box_says_the_range_too` (con un tabulador y un clic de verdad) | verde |
| RF-10 | `TestAskingForANumber` (5 de 6) | verde |
| RF-11 | `TestTheCells` (5) | verde |
| RF-12 | `KV::TestKeepingAValue` (6) | verde |
| RF-13 | `TestThePreciseBox` (5) | verde |
| RF-14 | `KV::TestTheContourDialog` (4), `KV::TestTheSnapDialog` (2) | verde |
| RF-15 | `test_numbers_v014.py`, sin tocar; `TestWhatIsShownIsWhatIsUsed.test_with_a_prefix_a_suffix_and_a_special_text` | verde |
| RF-16 | `TestAskingForANumber.test_the_census_reads_its_texts` | verde |

Contra la 0.2.7 (`531885b`, exportada) fallan 50 de los 51 casos nuevos. El que pasa,
`KV::TestTheContourDialog.test_every_box_still_writes`, vigila la regla 7 y no un fallo de la 0.2.7.

Los avisos se han mirado en capturas de los dos temas, en español. La CI de la
[PR #21](https://github.com/samuelsl27/OGR-GUI/pull/21) está en verde en Linux, Windows y macOS. Las suites de los
programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.8.md`, §3.

Lo que se encontró al validar: un aviso enseñado mientras se sale de la casilla no llegaba a verse, porque Qt lo cierra
con el cambio de foco (corregido, con su test); y dos tests de OGR SupraBlock tecleaban `-3` en un campo de 0 a 360.
