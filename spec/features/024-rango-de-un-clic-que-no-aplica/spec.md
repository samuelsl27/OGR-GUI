# Spec 024 — Un rango de un clic que no aplica se deshabilita con su motivo

> Estado: hecha (2027-01-02, v0.2.13)

## Contexto y objetivo

Lo pide la sesión de OGR Slip2D (2027-01-01, punto 1 de `_traspaso_ogr_gui_0.1.654`; su spec 014, paso 4): sin esto no puede
adoptar los contornos. Su botón *0 a 6* es el rango del factor de seguridad. En una corrida que da un coeficiente sísmico
crítico o un desplazamiento de Newmark, el mismo campo pinta otra magnitud y el rango no vale; Slip2D deshabilita el botón
y dice por qué. En `ogr_ui` un rango de un clic (`RangePreset`) está siempre disponible, para todos los campos.

## Usuarios / actores

- El ingeniero que ajusta la escala de un dibujo de contornos.
- El programa que da los campos y los rangos de un clic al diálogo.

## Historias de usuario

- H1: Como ingeniero quiero saber qué rangos sirven para el campo que miro, y por qué los otros no.

## Requisitos funcionales (EARS)

- **RF-1**: EL SISTEMA dejará que un programa diga, por cada rango de un clic, para qué campos no vale y el motivo de cada uno;
  si no dice nada, vale para todos.
- **RF-2**: SI el programa declara un motivo vacío, ENTONCES EL SISTEMA lo rechazará al declararlo, nombrando el rango.
- **RF-3**: MIENTRAS esté elegido un campo para el que un rango no vale, EL SISTEMA enseñará su botón deshabilitado, con el motivo
  entero en su ayuda, y no dejará pulsarlo con el ratón ni con el teclado.
- **RF-4**: CUANDO cambie el campo elegido, EL SISTEMA habilitará y deshabilitará los rangos según el nuevo, y un botón que
  vuelva a valer recuperará su ayuda.

## Requisitos no funcionales

Sin Qt en `ogr_ui.contours`. Inglés y español: el motivo lo traduce el programa, como la etiqueta del rango.

## Diseño

- D-4: lo que no aplica se deshabilita con su porqué, no se oculta. Como los modos que un campo no dibuja (spec 020).

## Qué cambia para los programas

Compatible. Quien no declare nada no nota nada. Hoy ningún programa que use `ogr_ui` da rangos de un clic.

- **OGR Slip2D**, al adoptar los contornos: el motivo de *0 a 6* para su campo del factor en una corrida de Ky o de Newmark.

## Casos límite

- Un motivo para un campo que el diálogo no tiene no hace nada: el programa puede declarar el rango una vez para todos sus diálogos.
- Si ningún rango vale para el campo, todos salen en gris.

## Fuera de alcance

- «Fit to results» habilitado cuando no hace nada (hoja de ruta).

## Criterios de finalización

- Todos los RF con su test y la suite entera en verde en las tres plataformas.
- La comprobación que pide Slip2D: con el factor en una corrida de Ky, en gris y con motivo; al elegir otro campo, disponible;
  al volver, en gris.

## Dudas abiertas

Ninguna.

## Validación

2027-01-02, en la rama `dev/024-026-slip2d-pasos-4-y-5`. Suite entera sin filtrar, con `--jobs 8`: 943 de 943, sin fugas. Los
tests son de `tests/test_range_gate_v0213.py`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestWhatARangeDeclares.test_by_default_it_is_for_every_field`, `test_what_it_declares_is_its_own_copy`; `TestTheDialog.test_the_others_stay`, `test_a_reason_for_a_field_it_does_not_have_does_nothing` | verde |
| RF-2 | `TestWhatARangeDeclares.test_an_empty_reason_is_refused_naming_the_range` | verde |
| RF-3 | `TestTheDialog.test_disabled_with_its_whole_reason`, `test_neither_the_mouse_nor_the_keyboard_use_it`, `test_the_reason_is_translated_by_the_program` | verde |
| RF-4 | `TestTheDialog.test_it_follows_the_field_there_and_back` | verde |

Lista de diseño:

- [x] No importa el núcleo ni ningún programa: el motivo y los campos llegan como argumento.
- [x] Sus textos: ninguno nuevo; el motivo lo traduce el programa.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado.
- [x] Cada control mueve lo que el diálogo devuelve; un rango que no vale no mueve nada.
- [x] El diálogo no cambia de tamaño: no tiene controles nuevos.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.13.md`, §5.
