# Plan 009 — Columnas de tabla que se leen enteras

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código y al probarlo

Las pruebas se hicieron el 2026-12-16 con el `.venv` del repositorio, sin pantalla, con Segoe UI 9
cargada a mano y el tema claro, en borradores fuera del repositorio:

- **Los cuatro defectos de la spec**, reproducidos solo con Qt (las cifras están en la spec).
- **La pieza de SupraBlock** (`ogr_suprablock/gui/columns.py`, commit `4af184a`) hace lo que pide la
  spec y tiene sus tests en verde allí. Tres cosas suyas no sirven tal cual a cualquier programa:
  - sabe que el usuario arrastra una columna por un atributo de su propia cabecera, así que con una
    cabecera que no es la suya no lo sabría (RF-11, RF-15);
  - cambia siempre la cabecera de la tabla por la suya, y con eso perdería una cabecera de una clase
    del programa y las columnas ocultas (RF-15, casos límite);
  - guarda una referencia de Python al modelo y no se entera de un modelo nuevo (RF-8).
- **Qt sin pantalla en Windows no tiene letras** (`QFontDatabase.families()` vacío): mide cada
  carácter como una caja de un cuadratín. El ajuste y el detector miden igual, así que los tests
  pasan, pero no miden lo que vería el ingeniero. Los tests de SupraBlock cargan Segoe UI para la
  prueba y la quitan después (RF-19).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Un módulo nuevo, `ogr_ui/columns.py`, junto a `dialog_size.py`: es una guarda sobre una tabla del programa, como las de los diálogos. Exporta `fit_columns`, `fitter_of`, `ColumnFitter`, `FittedHeader`, `widget_need`, `list_width`, `open_at_table_size`, `fit_list` y `SAMPLE`, con los mismos nombres que la copia de SupraBlock para que el cambio sea una línea | En `ogr_ui.widgets`: no es un widget que el programa pone, sino lo que le pasa a uno suyo | RF-1 |
| `fit_columns(view, elastic=None, adjust=False, floors=None, wrap_headers=True)`. Acepta `QTableView` (y sus hijas); otra vista da `TypeError` | Aceptar cualquier `QAbstractItemView`: `QTreeView` tiene otra cabecera (fuera de alcance) | RF-1, RF-5, RF-6, RF-12, RF-16 |
| El ajuste es un `QObject` hijo de la tabla, con nombre, que se encuentra con `findChild`; no guarda referencia de Python a la tabla ni al modelo (el modelo, por un `weakref`). Llamarlo otra vez devuelve el mismo | Un atributo en la tabla: un ciclo de Python entre los dos (como en `dialog_size`, D310) | NF memoria, casos límite |
| La medida: con el delegado (`itemDelegateForIndex(...).sizeHint`) y la opción de la vista (`initViewItemOption`), en las filas de RF-3; una casilla de una celda, por `widget_need` más lo que el estilo deja alrededor del texto de la celda (`SE_ItemViewItemText` sobre un rectángulo de prueba); la rejilla, 1 px | `sizeHintForColumn` de Qt: mide la casilla por lo que pide y no la ve cambiar | RF-2, RF-3, RF-4 |
| `widget_need`: una lista, su entrada más larga con su icono por `CT_ComboBox`; una casilla numérica, el texto de su línea más lo que el estilo le quita (`SC_SpinBoxEditField` y `SE_LineEditContents` sobre un rectángulo de prueba) y los 2 px de cada lado de `QLineEdit`; un rótulo y lo demás, su `sizeHint` | Medir la casilla numérica por su rango: es lo que hace Qt y no es lo que enseña | RF-4 |
| El reparto: lo que sobra en el `viewport` se reparte a partes iguales (el resto, de px en px desde la izquierda) entre las columnas de `elastic` que no ha movido el usuario; `None`, todas; `()`, ninguna. Sin sitio, cada columna su ancho y desplazamiento por píxeles | `Stretch` de Qt: corta la estirada cuando falta sitio | RF-6, RF-7 |
| Las columnas en modo `Interactive` y `setStretchLastSection(False)`: el ajuste es el único que da anchos | Dejar los modos del programa: Qt y el ajuste se pelearían | RF-2, RF-6 |
| Cuándo: las señales del modelo (filas, columnas, datos, cabeceras, `layoutChanged`, `modelReset`), `sectionCountChanged` de la cabecera (un modelo nuevo); en la tabla, `FontChange`, `StyleChange`, `LanguageChange`, `Polish`, `Show` y `Resize`; en su `viewport`, `ChildAdded`/`ChildRemoved` (una casilla puesta o quitada), `LayoutRequest` (un rótulo que cambia) y `Resize` (una barra que llega o se va). Todo pide una medida con un `QTimer` de 0 ms, una vez | Medir en cada señal: un `setData` por celda mediría la tabla entera por celda | RF-8, RF-9, RF-10 |
| Lo que la casilla cambia sin señal: una lista, por las señales de su modelo y `currentTextChanged`; una casilla numérica, por `textChanged` de su línea y, como lo escribe con las señales bloqueadas, por un filtro en su línea que compara el texto al pintarse con el medido | Leer todas las casillas a cada pintado de la tabla | RF-9 |
| El arrastre del usuario se reconoce con un filtro en el `viewport` de la cabecera (botón pulsado) y `sectionResized` fuera de lo que da el ajuste. Se olvida cuando cambian los textos o el número de las cabeceras | Un atributo de la cabecera propia: no funciona con la del programa (RF-15) | RF-11 |
| `FittedHeader(QHeaderView)`: guarda qué columnas pinta partidas; `sectionSizeFromContents` las mide con el salto, e `initStyleOptionForIndex` corta cada línea con «…» al ancho de la sección; su ayuda (`viewportEvent` con `ToolTip`) da la cabecera entera si no cabe y el modelo no da una | Cambiar el texto en el modelo: lo leen la exportación, el informe y los tests | RF-12, RF-13, RF-14 |
| La cabecera se cambia por una `FittedHeader` solo si `wrap_headers` y la de la tabla es un `QHeaderView` corriente; copia su nombre, alineación, mínimo de sección, si se pulsa, si se resalta, si se mueve, la ordenación, si está oculta y sus columnas ocultas. Con una de una clase del programa, o `wrap_headers=False`, se queda la suya y la cabecera va en una línea | Cambiarla siempre: perdería la del programa | RF-12, RF-15 |
| El partido: por cada espacio, las dos líneas, y se queda la de menos ancho si es menos que en una | Partir por la mitad de los caracteres: no deja las dos más parecidas en píxeles | RF-12 |
| `adjust=True`: `AdjustToContents` en la tabla, y al enseñarse da los anchos sin reparto más 8 caracteres medios repartidos (una casilla que después enseñe un texto más largo cabe sin que la ventana crezca). `open_at_table_size(window, at_least)` abre la ventana con `place_on_screen_of` sobre la de la que sale, o con `open_at_content_size` si no sale de ninguna | Un tamaño escrito a mano, el defecto | RF-16 |
| `fit_list(view)`: un hijo de la lista que pone en cada entrada su texto como ayuda (con las señales del modelo bloqueadas) y el ancho mínimo de la lista en el de su entrada más larga, su marco y su barra; mide de nuevo con el modelo, la letra y el estilo. `list_width(texts)`, el ancho de una lista desplegable con esos textos (para `floors`) | — | RF-17, RF-5 |
| `ogr_ui.testing.columns`: `cuts(view, rows=None)` da `(qué, fila, columna, texto, ancho, necesita)` de lo que no se ve entero, con piezas de Qt (`CT_HeaderSection`, el delegado, `CT_ComboBox` con la entrada elegida, el sitio de la línea de una casilla numérica, el `sizeHint` de un rótulo); en una lista, cada entrada contra el `viewport`. `interface_fonts()` carga la letra de la interfaz de Windows si Qt no tiene ninguna y la quita después | Que el detector use `widget_need` del ajuste: no detectaría un error del ajuste | RF-18, RF-19 |
| `interface_fonts()` no falla si no encuentra la carpeta de letras (Linux y macOS sin pantalla sí tienen): las medidas siguen siendo comparables | Fallar: la CI de macOS podría no tener ni una | RF-19 |

## Módulos

- `ogr_ui/columns.py` — nuevo.
- `ogr_ui/testing/columns.py` — nuevo; `ogr_ui/testing/__init__.py`, su línea en el docstring.
- `ogr_ui/__init__.py` y `pyproject.toml` — 0.2.3.dev0 al empezar y 0.2.3 al etiquetar.
- `docs/changelog/CHANGELOG_v0.2.3.md`, `docs/consumidores.md`, `roadmap.md` y la tabla
  «Estructura» de `AGENTS.md`.
- `ogr_ui/i18n/es.py` — nada: la pieza no tiene textos.

## Interfaces

```text
from ogr_ui.columns import fit_columns, open_at_table_size, fit_list

fit_columns(self.table)                              # cada columna entera; lo que sobra, para todas
fit_columns(self.table, elastic=(0,))                # lo que sobra, para el nombre
fit_columns(self.table, elastic=(), wrap_headers=False)   # sin reparto, cabecera en una línea
fit_columns(self.table, adjust=True)                 # la tabla pide su contenido
open_at_table_size(self)                             # y la ventana se abre a él
fit_list(self.list)

# en los tests del programa
from ogr_ui.testing.columns import cuts, interface_fonts
with interface_fonts():
    ...
    assert cuts(table) == []
```

## Compatibilidad

**Compatible** (0.2.3). Nada de lo que hay cambia.

## Estrategia de tests

`tests/test_columns_v023.py`, con letras de verdad (`interface_fonts`) y en los dos temas donde
mide la hoja:

- **El detector** (RF-18): encuentra la cabecera, la celda, la casilla numérica y la lista cortadas
  de una tabla estrecha, y nada en una holgada; una lista con una entrada larga.
- **Los controles** (criterios): los cuatro casos de la spec cortan con el modo de Qt y no con la
  pieza.
- **El ancho** (RF-2–RF-5): una fila fuera de la vista cuenta; 5 000 filas se miden en la muestra y
  en `widest_rows`; una columna vacía con `floors` no baja de él.
- **El sitio** (RF-6, RF-7): el reparto entre todas, entre una y entre ninguna; sin sitio, se
  desplaza.
- **Cuándo** (RF-8–RF-11): una casilla que cambia su texto con las señales bloqueadas, un rótulo, una
  lista; un modelo nuevo; la letra al doble; el arrastre del usuario y el olvido.
- **La cabecera** (RF-12–RF-15): en dos líneas y el modelo entero; su ayuda; `wrap_headers=False`;
  una cabecera del programa se conserva; las columnas ocultas y la ordenación se conservan.
- **La ventana y la lista** (RF-16, RF-17): la tabla pide su contenido; la ventana se abre a él dentro
  de la pantalla; la lista, con cada entrada entera y su ayuda.
- **Rendimiento**: 100 000 filas y 10 columnas, en menos de 400 ms.
- **Regla 5**: las letras, el tema y la hoja se restauran; las ventanas se borran.

## Riesgos

- **Que el estilo de macOS sin pantalla mida distinto la casilla numérica**: el ajuste y el detector
  usan rectángulos del estilo, no números fijos; lo dirá la CI.
- **Que una tabla enorme sin `widest_rows` corte una fila larga**: es el límite de RF-3, documentado.
