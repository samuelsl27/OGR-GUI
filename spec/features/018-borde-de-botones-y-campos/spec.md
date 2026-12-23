# Spec 018 — El borde de los botones y de los campos se ve

> Estado: hecha (2026-12-23, v0.2.10)

## Contexto y objetivo

La spec 017 dio borde a los botones de texto y dejó anotado lo que encontró al medir: el de un `QPushButton` («OK»,
«Cancel») y el de un campo están a 1,9:1 de la ventana en los dos temas, por debajo del 3:1 que pide D-10 para un control
(WCAG 2.1, 1.4.11). Desde la 0.2.9, además, un botón de texto se marca más que «OK». La propietaria pide arreglarlo el
2026-12-23.

Medido en la 0.2.9 contra el fondo de la ventana:

| Borde | Claro | Oscuro |
|---|---|---|
| Un botón y un campo | `#b0b0b0`, 1,95 | `#555`, 1,90 |
| El botón por defecto | `#4a90d9`, 3,01 | `#6a85b0`, 3,77 (2,81 con su relleno) |
| Un campo con el foco | `#4a90d9`, 3,01 | `#6a85b0`, 3,77 |

## Usuarios / actores

- El ingeniero que usa cualquier programa de la suite, en cualquiera de sus diálogos.
- Los programas, que no tienen que llamar a nada.

## Historias de usuario

- H1: Como ingeniero quiero ver dónde acaba un botón o un campo sin esforzar la vista.

## Requisitos funcionales (EARS)

- **RF-1**: EL SISTEMA dará a un `QPushButton` un borde a 3:1 o más del fondo de la ventana, del de una pestaña y del
  relleno del botón, en los dos temas, igual que el de un botón de texto; también deshabilitado, bajo el ratón y pulsado
  (en estos dos, frente al fondo).
- **RF-2**: EL SISTEMA dará a un campo (`QLineEdit`, `QSpinBox`, `QDoubleSpinBox`, `QComboBox`, `QPlainTextEdit` y
  `QTextEdit`) un borde a 3:1 o más de su relleno y del fondo, en los dos temas, también deshabilitado.
- **RF-3**: EL SISTEMA dará al botón por defecto su borde de 2 px en un color a 3:1 o más, distinto del de los demás.
- **RF-4**: MIENTRAS un campo tenga el foco, EL SISTEMA le dará un borde a 3:1 o más que se distinga del borde normal al
  menos tanto como en la 0.2.9 (1,54:1 en el claro y 1,99:1 en el oscuro).
- **RF-5**: EL SISTEMA no cambiará el tamaño de ningún botón ni campo, ni ninguna otra regla de las hojas.
- **RF-6**: EL SISTEMA dará esos colores como papeles de `ROLE_COLORS`: `button_border`, que ya existe, `field_border` y
  `focus_border`.

## Requisitos no funcionales

Los dos temas; Linux, Windows y macOS. En la hoja: los programas no llaman a nada.

## Diseño

- D-10 (3:1 un control; el foco se ve) y D-2 (una sola apariencia: los dos tipos de botón, con el mismo borde).
- Colores: el borde, los de la spec 017 (`#7f7f7f` y `#8a8a8a`); el botón por defecto, `selection_mark`; el foco,
  `#1f5fae` y `#b4cdea`.

## Qué cambia para los programas

Compatible, tercer número: **0.2.10**. **Se nota en todos los diálogos**: botones y campos, con el borde más marcado.
Ningún programa tiene que cambiar código. Un borde que ponga un programa (el de error de `ValueBox`) sigue mandando.

## Casos límite

- Un botón con hoja propia que solo cambia el fondo (el de elegir un color) gana el borde nuevo.
- Una lista desplegable no tiene cursor: su foco se ve solo por el borde. Por eso RF-4.

## Fuera de alcance

Encontrado al medir; se anota en «Lo que falta»:

- la barra de desplazamiento, a 1,67 y 1,90 de su carril;
- un `QPushButton` con el foco se dibuja igual que sin él, salvo que sea el botón por defecto, que mide 2 px más.

Los marcos de un grupo y de unas pestañas agrupan, no se pulsan: no necesitan 3:1.

## Criterios de finalización

- Todos los RF con su test, y la suite entera en verde en las tres plataformas.
- Las suites de OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock contra este árbol, en copias exportadas.
- Capturas de los dos temas miradas. La lista de diseño marcada.

## Dudas abiertas

Ninguna.

## Validación

2026-12-23, en la rama `dev/018-borde-de-botones-y-campos`. Suite entera sin filtrar, en serie: 834 de 834, sin fugas. Los
tests son de `tests/test_borders_v0210.py`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheBorder.test_it_is_seen_on_a_window_and_in_a_tab`, `test_the_colours_are_roles_of_the_theme`, `TestOnWindows.test_every_style_of_windows` | verde: 3,61 y 4,10 |
| RF-2 | los de RF-1 | verde |
| RF-3 | `TestTheBorder.test_the_default_button_is_not_as_the_others` y los de RF-1 | verde: 4,56 y 6,77 |
| RF-4 | `TestTheFocus.test_a_field_with_the_focus` | verde: 1,59 y 2,11 con el borde normal |
| RF-5 | `TestNothingMoves.test_every_size_is_the_same`; las reglas de las dos hojas, comparadas con las de la `v0.2.9`: solo cambian las de los siete controles y sus `:focus` y `:default` | verde |
| RF-6 | `TestTheBorder.test_the_colours_are_roles_of_the_theme`, `TestTheFocus.test_a_field_with_the_focus` | verde |

Lista de diseño:

- [x] No importa el núcleo ni ningún programa.
- [x] Sus textos: no aplica, no hay ninguno.
- [x] Sus colores son papeles del tema; probada en los dos temas y mirada en una captura con la plataforma `windows`.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado.
- [x] Papeles nuevos con nombre de uso, `field_border` y `focus_border`, en los dos temas, a 3:1 o más.
- [x] Icono nuevo: no aplica.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.10.md`, §3.
