# OGR GUI 0.2.11 — 2026-12-25

Un cambio compatible que pide OGR SupraBlock (su R02-28):
[spec 019](../../spec/features/019-paletas-intervalo-y-tabla-propia/spec.md), **más paletas, el intervalo por su tamaño y una
tabla de colores propia** en los contornos.

## 1. Qué cambia

| Pieza | 0.2.10 | 0.2.11 |
|---|---|---|
| `PALETTES` | siete | doce: Turbo, Magma, Plasma, Cividis y Batlow, con los 256 colores de sus autores (`ogr_ui.palette_tables`) |
| `ContourSettings.interval_size` | — | el tamaño de cada banda; 0, por número |
| `ContourSettings.table_name`, `table_mode`, `table_colours` | — | la tabla propia, que se dibuja con `palette = "Custom table"` (`CUSTOM_PALETTE`) |
| `ContourSettings.apply_interval_size()`, `colours()` | — | recalcular las bandas; los colores que se usan |
| `bands_of_size`, `sample_colours`, `is_colour`, `MAX_BANDS` | — | nuevos en `ogr_ui.contours` |
| «Contour Options...» | una columna | dos: a la derecha, el aspecto y la tabla propia; «Intervals given by:» elige entre el número y el tamaño |

Los campos que se guardan:

| Campo | Valores | Por defecto |
|---|---|---|
| `interval_size` | número finito mayor que 0; cualquier otra cosa es 0, «por número» | `0.0` |
| `table_name` | texto (60 caracteres en el diálogo) | `""` |
| `table_mode` | `"interpolated"`, `"bands"` | `"interpolated"` |
| `table_colours` | lista de hasta 256 `"#rrggbb"`, del valor menor al mayor; con uno mal escrito, la lista entera se ignora | `[]` |
| `palette` | además de los nombres de `PALETTES`, `"Custom table"` | el de antes |

## 2. Qué se decidió

- **Con un tamaño, todas las bandas miden lo pedido y el máximo sube** hasta el final de la última: de 0 a 437 de 50 en 50 son
  nueve bandas, hasta 450. Los programas pintan bandas iguales entre el mínimo y el máximo; con la última más estrecha, la
  vista 3D habría dibujado unos límites y la leyenda habría escrito otros. `vmax` e `intervals` guardan lo que sale.
- **Con el rango automático**, `fit_to` recalcula el número y el máximo desde los datos, no desde el máximo de antes.
- **Más de 256 bandas**: cada una mide el menor múltiplo entero del tamaño que deja 256 o menos. El tamaño pedido se conserva.
- **Un color por banda y faltan colores**: las bandas que faltan llevan el último, y el diálogo lo dice.

## 3. Qué se encontró

- **Redondear hacia arriba sin más añade bandas**: (1.1 − 0.2) / 0.3 da 3.0000000000000004. La tolerancia sale del error de los
  tres números; probado con 200 000 divisiones exactas y otras tantas que no lo son.
- **La «cividis» de Matplotlib no es la que publican sus autores en su repositorio**: hay hasta 23/255 de diferencia en un
  canal (el color 32 es `#1a386f` allí y `#06366e` en `pnnl/cmaputil`). Aquí va la de los autores. Turbo, Magma y Plasma sí
  coinciden.
- **Las licencias piden que su texto acompañe a la copia**, y `THIRD_PARTY.md` no se instala: van en `LICENSE-PALETTES.txt`, que
  setuptools mete en el paquete. La de Cividis (Battelle) es de tipo BSD con una cláusula sobre el uso de su nombre.
- **Con la tabla propia en la misma columna, el diálogo no cabía** en una pantalla de 768 px de alto: por eso son dos.
- **El rango automático sin resultados** (OGR SupraBlock no se los da al diálogo): con un tamaño, el diálogo dice que el número
  dependerá de los resultados, en vez de contar sobre un rango que no es.
- **Un texto nuevo chocaba con uno de OGR SupraBlock**, y lo vio su suite: «Automatic» es allí «Automática» (una longitud) y
  aquí era «Automático» (un número). Un programa pisa los textos de este paquete al registrar los suyos, así que el diálogo
  habría salido con el género cambiado. El texto es ahora «From the results». Comparados los diccionarios de los tres programas
  de bloques con el de esta versión: ninguna clave con dos traducciones.

## 4. Qué tiene que hacer un programa

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.11`. Nada más: dibuja con `intervals`, `vmin` y `vmax`.
- **OGR SupraBlock**: la recibe con la etiqueta de OGR-CoreBlock. Guarda `to_dict` tal cual: los campos nuevos van con él.
- **OGR InfraBlock**: igual. Convierte los límites a la unidad del proyecto después de ajustar, y eso sigue valiendo: el tamaño
  está en la unidad del diálogo, y el número de bandas ya está calculado.
- **OGR FEM2D**, cuando suba: donde pone los límites a mano (`gui/interpret/window.py`, el rango propio), llamar después a
  `apply_interval_size()`; si no, un tamaño dado no se respeta al cambiar ese rango.
- Un programa que use `ContourOptionsDialog.lbl_step`: ahora es `sp_size`. Ninguno lo hacía.

## 5. Tests

OGR-GUI, la suite entera sin filtrar y en serie: 881 de 881, sin fugas.

Los programas, desde una copia exportada de cada uno y con este árbol por delante en el `PYTHONPATH`:

| Programa | Pasan | Fallan | Omitidos |
|---|---|---|---|
| OGR-CoreBlock v0.1.29 | 1324 | 7 | 18 |
| OGR InfraBlock, `main` en `f069658` | 1605 | 2 | 5 |
| OGR SupraBlock, `main` en `9d76cee` | 1846 | 2 | 24 |
| OGR FEM2D, `main` en `5a0ac34`, solo los tests de contornos | 29 | 0 | — |

Las suites corrieron antes de cambiar el texto «Automatic». Después se repitió la de OGR-GUI y el test de textos de OGR
SupraBlock, que pasa. Las tres de los programas no se han repetido enteras: el cambio es solo ese texto.

La causa de cada fallo:

- **OGR SupraBlock, los textos en español**: era de esta versión, corregido (§3).
- **OGR SupraBlock, la ventana en menos de 3 s**: 3.00 s con el PC cargado. Repetido 8 veces con cada versión, falla 1 con esta y
  2 con la 0.2.8.
- **OGR InfraBlock, los dos**: comparan la versión de la copia (0.1.0) con la instalada en su entorno (0.1.1).
- **OGR-CoreBlock, la lista de archivos con git**: la copia exportada no tiene git.
- **OGR-CoreBlock, seis tests de tiempo**, con la CPU al 99 %. Repetidos solos: la proyección, el millón de resistencias y los
  diez mil bloques pasan. La revisión del repositorio, el arrastre de la red estereográfica y el bloque de dos partes fallan a
  ratos o siempre también con la 0.2.8. No hay una medida con el PC libre.
