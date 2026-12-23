# OGR GUI 0.2.10 — 2026-12-23

Un cambio compatible que pide la propietaria:
[spec 018](../../spec/features/018-borde-de-botones-y-campos/spec.md), **el borde de los botones y de los campos se ve**.
Es lo que quedó anotado al medir la spec 017.

## 1. Qué cambia

| Pieza | 0.2.9 | 0.2.10 |
|---|---|---|
| El borde de un `QPushButton` y de un campo (`QLineEdit`, `QSpinBox`, `QDoubleSpinBox`, `QComboBox`, `QPlainTextEdit`, `QTextEdit`) | `#b0b0b0` (claro) y `#555` (oscuro): 1,95 y 1,90 con la ventana | `#7f7f7f` y `#8a8a8a`: 3,61 y 4,10, el mismo que un botón de texto |
| El borde del botón por defecto, de 2 px | `#4a90d9` y `#6a85b0`: 3,01 y 3,77 | `selection_mark`, `#2f6fbf` y `#9ab6d6`: 4,56 y 6,77 |
| El borde de un campo con el foco | `#4a90d9` y `#6a85b0` | `#1f5fae` y `#b4cdea`: 5,72 y 8,67 |
| `theme_color("field_border")`, `theme_color("focus_border")` | — | nuevos |

Ningún botón ni campo cambia de tamaño, y ninguna otra regla de las hojas cambia. El programa no tiene que llamar a nada.

## 2. Qué se encontró

- **Oscurecer solo el borde normal habría escondido el foco.** En el tema claro, el azul de antes quedaba a 1,20:1 del
  borde nuevo (eran 1,54). Una lista desplegable no tiene cursor: su foco se ve solo ahí. Con los colores nuevos, 1,59 en el
  claro y 2,11 en el oscuro (era 1,99).
- **Un borde de foco de 2 px se descartó**: `ValueBox`, de OGR-CoreBlock, pone el suyo de error, de 1 px, mientras se
  teclea, y la casilla habría cambiado de alto.
- **Quedan dos cosas en «Lo que falta»** de las referencias de diseño: la barra de desplazamiento, a 1,67 y 1,90 de su
  carril; y un `QPushButton` con el foco, que se dibuja igual que sin él salvo que sea el botón por defecto, y este mide 2 px
  más que los otros.

## 3. Tests

- `tests/test_borders_v0210.py` (7 casos): el borde medido en la imagen de 17 controles y estados, sobre la ventana y
  dentro de una pestaña, en los dos temas; los colores; el foco; los tamaños; y en Windows, los cuatro estilos. Contra la
  0.2.9 fallan 6; el que pasa, `test_the_control`, comprueba que la medida da menos de 2 con los colores de antes.
- La suite entera de este repositorio, sin filtrar y en serie: 834 de 834.
- Las suites de los programas, en copias exportadas, contra este árbol. Ningún fallo es de este cambio:
  - **OGR-CoreBlock** (`16b8097`, su `v0.1.27`): 1300 en verde y 11 en rojo: 10 de tiempos y uno porque la copia no tiene
    git;
  - **OGR SupraBlock** (`56dcbf2`): 1692 en verde y 1 en rojo, de tiempos;
  - **OGR InfraBlock** (`f41454f`): 1538 en verde y 5 en rojo, de tiempos.

  Corrieron a la vez y con el equipo ocupado. Los siete de tiempos que arrancan el programa o dibujan se han repetido
  solos, dos veces con cada versión: dos pasan siempre; los otros cinco fallan alguna vez, o siempre, con la 0.2.9 y con esta.

## 4. Qué tiene que hacer un programa

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.10`, que trae también la 0.2.9. Nada más.
- **OGR InfraBlock y OGR SupraBlock**: la reciben con la etiqueta de OGR-CoreBlock, sin nada que cambiar por esta versión.
  Lo que InfraBlock quita por la 0.2.9 está en `CHANGELOG_v0.2.9.md`, §4.
- **OGR FEM2D**, cuando suba: nada.
- **OGR Slip2D y OGR Data**: nada; no lo usan.
