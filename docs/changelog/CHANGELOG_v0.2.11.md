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

## 4. Qué tiene que hacer un programa

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.11`. Nada más: dibuja con `intervals`, `vmin` y `vmax`.
- **OGR SupraBlock**: la recibe con la etiqueta de OGR-CoreBlock. Guarda `to_dict` tal cual: los campos nuevos van con él.
- **OGR InfraBlock**: igual. Convierte los límites a la unidad del proyecto después de ajustar, y eso sigue valiendo: el tamaño
  está en la unidad del diálogo, y el número de bandas ya está calculado.
- **OGR FEM2D**, cuando suba: donde pone los límites a mano (`gui/interpret/window.py`, el rango propio), llamar después a
  `apply_interval_size()`; si no, un tamaño dado no se respeta al cambiar ese rango.
- Un programa que use `ContourOptionsDialog.lbl_step`: ahora es `sp_size`. Ninguno lo hacía.
