# OGR GUI 0.2.3 — 2026-12-16

Un cambio compatible, la [spec 009](../../spec/features/009-columnas-que-caben/spec.md): **columnas
de tabla que se leen enteras**. Lo pidió OGR SupraBlock el 2026-12-16
(`Block/Promps/2026_12_16_suprablock_pide_ogr_gui_columnas_que_caben.md`, corrección R01-14 de su
revisión 01), con copia a OGR InfraBlock y a OGR-CoreBlock, cuyas tablas usan los mismos modos de
Qt. La pieza sale de la copia de SupraBlock (`ogr_suprablock/gui/columns.py`, `4af184a`), con lo que
se cambió al moverla (§2).

## 1. Qué cambia

| Pieza | 0.2.2 | 0.2.3 |
|---|---|---|
| `ogr_ui.columns` (`ogr_ui/columns.py`) | — | nueva: `fit_columns`, `fitter_of`, `ColumnFitter`, `FittedHeader`, `open_at_table_size`, `fit_list`, `list_width`, `widget_need`, `section_need`, `header_font`, `SAMPLE` |
| `ogr_ui.testing.columns` (`ogr_ui/testing/columns.py`) | — | nueva: `cuts`, `interface_fonts` |

Nada más cambia. Una tabla que no llama a `fit_columns` se dimensiona como antes.

Lo que hace `fit_columns(view, elastic=None, adjust=False, floors=None, wrap_headers=True)` sobre un
`QTableView` o un `QTableWidget`:

- **Cada columna, entera**: el ancho de su contenido o de su cabecera, el mayor, y nunca menos que el
  mínimo de sección.
  - El contenido se mide con el delegado de la tabla en cada fila hasta 500; con más, en 500
    repartidas, la última y las que el modelo nombre en un método `widest_rows()`.
  - Una casilla puesta en una celda se mide por lo que enseña, más lo que el estilo deja alrededor
    del texto de la celda: una lista, su entrada más larga con su icono; una casilla numérica, el
    texto de su línea con su marco y sus flechas; un rótulo, su texto.
  - `floors={columna: función}`: el ancho de la casilla de una columna antes de que tenga filas
    (`list_width(textos)` para una lista), para un diálogo que abre con la tabla vacía.
- **Lo que sobra**, a partes iguales entre las columnas de `elastic`: `None`, todas; `(0,)`, la
  primera; `()`, ninguna. **Lo que falta**: la tabla se desplaza por píxeles y no recorta ninguna.
- **Vuelve a medir**, una vez y al volver al bucle de eventos, cuando cambian el modelo (filas,
  columnas, datos, cabeceras) o la tabla recibe otro; cuando se pone o se quita una casilla, o una
  casilla cambia lo que enseña, también si lo escribe con las señales bloqueadas; y cuando cambian la
  letra, el estilo, el idioma o el tamaño.
- **El ancho que arrastra el usuario** se conserva hasta que cambian las columnas.
- **La cabecera en dos líneas** (`wrap_headers=True`, de partida): la que es más ancha que su
  contenido y tiene espacios se pinta partida por el espacio que deja la columna más estrecha. El
  modelo sigue dando el texto entero. Si la columna se estrecha a mano, cada línea se corta con «…» y
  la ayuda emergente da la cabecera entera, salvo que el modelo dé una propia.
  - Para eso la cabecera de la tabla pasa a ser una `FittedHeader`, que conserva el nombre, la
    alineación, el mínimo de sección, si se pulsa, se resalta o se mueve, la ordenación, las columnas
    ocultas y si está oculta.
  - Una cabecera de una clase del programa se conserva, en una línea. Con `wrap_headers=False`,
    también la corriente.
- **`adjust=True`**: la tabla pide como tamaño el de su contenido, 8 caracteres medios más ancho (una
  casilla que después enseñe un texto más largo sigue cabiendo sin que la ventana crezca), y
  `open_at_table_size(ventana, al_menos=QSize(480, 320))` abre la ventana a él, dentro de la pantalla
  y centrada en la ventana de la que sale (`place_on_screen_of`).
- **`fit_list(lista)`**: un `QListView` o `QListWidget` tan ancho como su entrada más larga, y cada
  entrada entera en su ayuda emergente.
- **Sin textos ni colores propios**. Vive como hija de la tabla, sin referencia de Python a ella; una
  segunda llamada devuelve el mismo ajuste.

Lo que hacen las de los tests:

- **`cuts(vista, rows=None)`** devuelve lo que una tabla o una lista no enseña entero, como
  `(qué, fila, columna, texto, ancho, necesita)`: `"header"` (cada línea), `"header height"`,
  `"cell"`, `"widget"` (una lista, una casilla numérica o un rótulo de una celda) o `"entry"` (una
  entrada de una lista). Lo mide con las piezas de Qt, no con el ajuste. Una columna más ancha que la
  vista no es un corte: la vista se desplaza.
- **`interface_fonts()`**: un `with` que, si Qt no tiene ninguna letra (sin pantalla en Windows),
  carga Segoe UI de la carpeta de Windows a 9 puntos, y deja la letra de la aplicación y la base de
  letras como estaban. En Linux y macOS sin pantalla Qt sí tiene letras, y no hace nada.

## 2. Qué se encontró

- **Los cuatro defectos de la petición, reproducidos aquí solo con Qt** (2026-12-16, sin pantalla,
  con Segoe UI 9 y el tema claro):
  - una casilla numérica en una columna `ResizeToContents` cuyo rango, sufijo y valor cambian
    después de ponerla: la columna se queda en 67 px y su línea tiene 48 px para «-123456.75 kPa»,
    que pide 79;
  - una columna `Stretch` con «Factor of safety (critical)»: 89 px para 134;
  - 19 columnas de «-422.44» con la cabecera «Force to Prevent Toppling (kN/m)»: 3 895 px para 874
    de números;
  - dos columnas cortas con la última estirada en 573 px: la segunda se queda con 522.
- **Qt mide una sección de la cabecera en negrita** (`QHeaderView::sectionSizeFromContents` pone la
  letra en negrita, porque pinta así la sección resaltada de la celda elegida). La copia de
  SupraBlock medía sin negrita: 180 px para «Force to Prevent Toppling (kN/m)» cuando Qt pide 191 (194
  y 205 en el tema oscuro). Con una celda elegida en esa columna, la cabecera se cortaría. `ogr_ui`
  mide como Qt, en la pieza y en el detector.
- **Tres cosas de la copia que no servían a cualquier programa**, cambiadas al moverla:
  - sabía que el usuario arrastraba una columna por un atributo de su propia cabecera; ahora lo ve
    un filtro en la cabecera, sea cual sea;
  - cambiaba siempre la cabecera por la suya, y con ella perdía una cabecera de una clase del
    programa y las columnas ocultas; ahora conserva las dos;
  - guardaba una referencia de Python al modelo y no se enteraba de uno nuevo; ahora la guarda débil
    y vuelve a medir con un modelo nuevo.
- **Qt sin pantalla en Windows no tiene letras** y mide cada carácter como una caja de un
  cuadratín. El ajuste y el detector miden igual, así que los tests pasan también así (comprobado con
  la carpeta de letras escondida), pero no miden lo que vería el ingeniero: por eso
  `interface_fonts()`.
- **Las suites de los programas, contra el árbol de la 0.2.3**: OGR FEM2D, 2962 de 2965 (el que
  falla por fijar otra versión y dos de tiempos que, solos, pasan); OGR-CoreBlock, 1222 de 1231 (uno
  que necesita git y ocho de tiempos con la máquina ocupada, que no se repitieron: la propietaria
  decidió cerrar sin esperar a tenerla libre). El detalle, en la validación de la spec.
- **Ajustar 100 000 filas y 10 columnas** tarda unos 125 ms en este PC (la primera vez, 187), con la
  muestra de 500 filas.

## 3. Tests

`tests/test_columns_v023.py` tiene 30 casos, con letras de verdad:

- **El detector**: encuentra la cabecera, la celda, la casilla numérica, la lista y el rótulo
  cortados de una tabla estrecha, y nada en una holgada; una entrada de una lista más ancha que la
  lista. Solo mide tablas y listas. Las letras se quitan después.
- **Los controles**: la casilla que crece, la columna `Stretch` y la última estirada cortan o
  descompensan con el modo de Qt, y no con la pieza; las 19 columnas de cabecera larga pasan de más
  del doble de sus números a menos de tres cuartos de lo que daba Qt.
- **El ancho**: una fila fuera de la vista cuenta; 5 000 filas se miden en la muestra, la última y la
  que nombra el modelo; `floors`; el reparto entre todas, una y ninguna; sin sitio, se desplaza; la
  tabla pide su contenido y su ventana se abre a él dentro de la pantalla; 100 000 filas en menos de
  400 ms.
- **Cuándo**: una lista, una casilla numérica y un rótulo que cambian lo que enseñan, en los dos
  temas; un modelo nuevo, otras filas y otras cabeceras; la letra al doble; el arrastre del usuario y
  su olvido; una tabla borrada con una medida pendiente.
- **La cabecera**: en dos líneas con el modelo entero, en los dos temas; sin espacios, en una; su
  ayuda, y la del modelo cuando la da; cada línea cortada con «…»; `wrap_headers=False` mide como Qt;
  una cabecera del programa se conserva; las columnas ocultas, la ordenación y la cabecera oculta se
  conservan.
- **La lista**: tan ancha como su entrada más larga, con su ayuda, también al añadir una.

## 4. Qué tiene que hacer un programa

Nada, si no lo quiere. Para usarlo:

```python
from ogr_ui.columns import fit_columns, fit_list, open_at_table_size

fit_columns(self.table)                              # cada columna entera; lo que sobra, para todas
fit_columns(self.table, elastic=(0,))                # lo que sobra, para el nombre
fit_columns(self.table, elastic=(), wrap_headers=False)   # sin reparto y la cabecera en una línea
fit_columns(self.table, adjust=True)                 # y, al abrir su ventana:
open_at_table_size(self)
fit_list(self.list)
```

Y en sus tests:

```python
from ogr_ui.testing.columns import cuts, interface_fonts

with interface_fonts():
    ...
    assert cuts(window.table) == []
```

- **Quitar lo que contradice el ajuste**: `ResizeToContents`, `Stretch`, `setStretchLastSection`,
  `resizeColumnsToContents` y los anchos de columna escritos a mano en esa tabla; el ajuste pone las
  columnas en `Interactive`.
- **Un modelo con muchas filas** puede dar `widest_rows()` (las filas de texto más largo) para que
  se midan aunque no caigan en la muestra.
- **OGR-CoreBlock** sube la fijación de su extra `[gui]` a `v0.2.3`, y puede ajustar con ella las
  tablas de sus editores (`ogr_coreblock/ui/editors/`: `bolts.py`, `orientations.py`,
  `standards.py`).
- **OGR SupraBlock y OGR InfraBlock** lo reciben con la etiqueta siguiente de OGR-CoreBlock
  (decisión de la propietaria del 2026-12-06).
  - **SupraBlock** cambia `ogr_suprablock.gui.columns` por `ogr_ui.columns` (los mismos nombres) y
    su `tests/_columns.py` por `ogr_ui.testing.columns` (`real_fonts` pasa a ser `interface_fonts`;
    `cuts` es igual), y quita las dos copias. Al cambiar, su cabecera mide en negrita, como Qt (§2):
    alguna columna de cabecera larga sale unos píxeles más ancha. `fitter_of` ya no busca un hijo
    llamado `column_fitter`, sino `ogr_column_fitter`: un test que lo busque por nombre usa
    `fitter_of`.
  - **InfraBlock** lo pone en sus tablas (`ogr_infrablock/gui/`: `automation_dialog.py`,
    `coordinate_table.py`, `statistics_dialog.py` y las demás).
- **OGR FEM2D**: nada. Lo puede usar en cualquier tabla.
