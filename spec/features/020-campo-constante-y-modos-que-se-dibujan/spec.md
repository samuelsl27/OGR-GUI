# Spec 020 — Un campo constante, de un color; y solo los modos que se dibujan

> Estado: hecha (2027-01-01, v0.2.12)

## Contexto y objetivo

Dos defectos de los contornos que la sesión de OGR Slip2D corrigió en los suyos y avisó el 2027-01-01 (puntos A1 y B1
de su traspaso; sus D570, 0.1.626, y D572, 0.1.649). Reproducidos aquí en `b50f006`:

- **Un campo constante se pinta con toda la paleta.** Lo que sale de un cálculo lleva ruido de redondeo, y `fit_to`
  solo ensancha el rango cuando el máximo no pasa del mínimo. Cuatro valores de 25 que se diferencian en 3e-12 salen
  con cuatro colores. Lo sufren OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock, que ajustan con `fit_to`.
- **El diálogo ofrece modos que no hacen nada.** En la vista 3D de OGR-CoreBlock, medido con la 0.2.11, *Off*, *Lines*
  y *Filled (with lines)* dan la misma tabla de colores que *Filled*. OGR SupraBlock y OGR InfraBlock abren el diálogo
  con los cinco modos. En OGR Slip2D pasaba con el mapa de centros. Choca con la regla 7.

## Usuarios / actores

- El ingeniero que lee un dibujo de contornos y elige cómo se pinta.
- El programa que declara sus campos (`ContourField`).

## Historias de usuario

- H1: Como ingeniero quiero que un campo que vale lo mismo en todas partes se vea de un color, para no leer en él una
  variación que no hay.
- H2: Como ingeniero quiero saber qué modos sirven para el campo que miro y por qué los otros no.

## Requisitos funcionales (EARS)

- **RF-1**: CUANDO se ajuste el rango a unos valores cuyo mínimo y cuyo máximo ajustado se diferencien en no más de
  1e-9 del mayor de los dos en valor absoluto, EL SISTEMA dará el rango que da a un campo constante, y todos esos
  valores tendrán el mismo color.
- **RF-2**: CUANDO se diferencien en más, EL SISTEMA dará el rango que daba la 0.2.11.
- **RF-3**: EL SISTEMA dejará que un programa diga, por campo, qué modos no dibuja y el motivo de cada uno; si no dice
  nada, los dibuja todos.
- **RF-4**: SI el programa declara un modo que no existe, un motivo vacío, o que no dibuja el modo del que parte el
  campo, ENTONCES EL SISTEMA lo rechazará al declararlo, nombrando el campo.
- **RF-5**: MIENTRAS esté elegido un campo, EL SISTEMA enseñará deshabilitados los modos que no dibuja, con su motivo
  entero en la ayuda de cada uno, y no dejará elegirlos con el ratón ni con el teclado.
- **RF-6**: CUANDO el diálogo se abra con un modo que el campo no dibuja, EL SISTEMA elegirá el modo del que parte el
  campo, y eso devolverá al aceptar.
- **RF-7**: CUANDO cambie el campo elegido, EL SISTEMA habilitará y deshabilitará los modos del nuevo.

## Requisitos no funcionales

Sin Qt en `ogr_ui.contours`. Inglés y español: el motivo lo traduce el programa, como la etiqueta del campo.

## Diseño

- D-4 (lo que no aplica se deshabilita con su porqué, y una opción que no hace nada no existe) y D-12 (la leyenda y los
  colores dicen la verdad).

## Qué cambia para los programas

Compatible: va en la **0.2.12**.

- **OGR-CoreBlock**: nada que cambiar; su vista 3D pinta bien un campo constante al subir.
- **OGR SupraBlock y OGR InfraBlock**: declarar en su `ContourField` que la vista 3D no dibuja *Off*, *Lines* ni
  *Filled (with lines)*, con su motivo. Hasta entonces el diálogo los sigue ofreciendo.
- **OGR FEM2D**: dibuja los cinco. El rango de su dibujo no pasa por `fit_to`: tiene su propia comparación.
- **OGR Slip2D**, al adoptarlo: lo suyo (`has_iso_lines`, `no_iso_lines_reason`) es lo que declara su campo.

## Casos límite

- **El ruido alrededor de cero no se reconoce**: la comparación es relativa, y de −1e-9 a 2e-9 puede ser un campo de
  verdad. Por debajo de 1e-12 de ancho ya salía de un color.
- Con un tamaño de intervalo, el rango del campo constante se ajusta igual y las bandas salen de él.
- Un campo que vale 1000 y varía en 1e-7 es, para el dibujo, constante.

## Fuera de alcance

- Dibujar *Off* o isolíneas en la vista 3D: es de OGR-CoreBlock.
- «Fit to results» habilitado cuando no hace nada (hoja de ruta).

## Criterios de finalización

- Todos los RF con su test, que falla en la 0.2.11 donde el RF cambia algo, y la suite entera en verde en las tres
  plataformas.
- La suite de OGR-CoreBlock contra este árbol.
- El changelog, `consumidores.md` y los avisos a los programas.

## Dudas abiertas

Ninguna.

## Validación

2027-01-01, en la rama `dev/020-022-traspaso-slip2d`. Suite entera sin filtrar, con `--jobs 4`: 914 de 914, sin fugas. Los
tests son de `tests/test_constant_field_v0212.py` y `tests/test_contour_modes_v0212.py`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestAConstantField`, los cuatro: signo, tamaño, modo, dirección, percentil y tamaño de intervalo | verde |
| RF-2 | `TestAFieldThatVaries.test_it_keeps_its_own_ends` | verde, también en la 0.2.11 |
| RF-3 | `TestWhatAFieldDeclares.test_by_default_it_draws_them_all`, `test_what_it_declares_is_its_own_copy`; `TestTheDialog.test_a_field_that_says_nothing_has_the_five` | verde |
| RF-4 | `TestWhatAFieldDeclares.test_a_wrong_declaration_is_refused_naming_the_field` | verde |
| RF-5 | `TestTheDialog.test_what_is_not_drawn_is_disabled_with_its_whole_reason`, `test_the_keyboard_does_not_reach_it`, `test_the_reason_is_translated_by_the_program` | verde |
| RF-6 | `TestTheDialog.test_a_stored_mode_that_is_not_drawn_goes_to_the_start` | verde |
| RF-7 | `TestTheDialog.test_the_modes_follow_the_field` | verde |

Contra la 0.2.11 fallan 12 de los 14; los otros dos vigilan lo que no cambia.

Lista de diseño:

- [x] No importa el núcleo ni ningún programa.
- [x] Sus textos: ninguno nuevo; el motivo lo traduce el programa.
- [x] Sus colores, los del tema; la lista abierta y la ayuda, miradas en una captura con la plataforma `windows`, en los dos temas.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado.
- [x] Cada control mueve lo que el diálogo devuelve: un modo que no se dibuja ya no se puede elegir.
- [x] El diálogo no cambia de tamaño: no tiene controles nuevos.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.12.md`, §5.
