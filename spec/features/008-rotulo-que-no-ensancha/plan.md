# Plan 008 — Un rótulo de la barra que no ensancha la ventana

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código y al probarlo

Las pruebas se hicieron el 2026-12-14, con el `.venv` del repositorio (PySide6 de `pyproject.toml`),
sin pantalla, en borradores fuera del repositorio:

- **`ElidingStatusBar`** corta su mensaje con lo que dejan libre los permanentes (`message_room`).
  Un permanente más estrecho le deja más sitio, y la barra no necesita cambiar.
- **El defecto, medido**: una ventana con un `QLabel` permanente pide de ancho mínimo 230 px con 10
  caracteres, 12 062 px con 1 000 y 1 200 158 px con 100 000. Con un rótulo cuyo mínimo es fijo, el
  mínimo de la ventana se queda en 66 px. Su tamaño preferido, en cambio, sigue en 524 311 px con
  10 000 avisos: por eso RF-3.
- **El `QLabel` sirve de base sin pagar su texto**: guardar en él un texto de 1 000 000 de
  caracteres, plano o con marcas, tarda 1 ms si el rótulo da sus propios tamaños y se pinta él.
  `QLabel` deja el documento de formato para cuando lo pinta o lo mide.
- **El nombre accesible ya es el de RF-14**: el de un `QLabel` es su texto sin marcas (de
  `<b>FS 1.05</b>\nnext` lee «FS 1.05 next», en 16 ms con 1 000 000 de caracteres), y uno que el
  programa pone con `setAccessibleName` manda sobre él.
- **Las marcas**: `QtGui.Qt.mightBeRichText` es la regla de «formato automático» de `QLabel`, y
  tarda menos de 1 ms con 1 000 000 de caracteres. Detecta `<b>FS 1.05</b>` y
  `FS 1.2 <i>(nota)</i>`; `a < b` no. Para quitar las marcas sirve
  `QTextDocumentFragment.fromHtml(...).toPlainText()`, que tarda 19 ms con 1 000 000 de caracteres.
- **El corte**: `QFontMetrics.elidedText` tarda 96 ms con 1 000 000 de caracteres, y
  `horizontalAdvance` 75 ms. Caben en los 400 ms si se calculan una vez por cambio y no en cada
  pintado.
- **El estilo**: con `setStyleSheet("color: #ff0000;")`, la paleta del rótulo pasa a tener
  `WindowText` #ff0000. Lo que se pinta con la paleta del widget lleva el color de su hoja (RF-13).
- **El censo de textos** (`ogr_ui.testing.texts`) solo cuenta literales con letras: «…» y « · » no
  entran.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Una clase nueva, `StatusLabel(QLabel)`, en `ogr_ui/widgets/status_label.py`, exportada desde `ogr_ui.widgets`. Se llama como la de SupraBlock para que el cambio sea una línea | Que `ElidingStatusBar.addPermanentWidget` limite todo lo que recibe: fuera de alcance en la spec, porque cambiaría cómo se dimensiona lo que ya está en la barra | RF-1 |
| El texto entero se guarda en el propio `QLabel` (`setText` de la base). Así `text()`, el nombre accesible y `setAccessibleName` funcionan como en uno corriente sin escribir nada | Guardarlo aparte y dar a la base un texto vacío o cortado: `text()` y el lector de pantalla tendrían que reescribirse, y un `setAccessibleName` del programa se confundiría con el del rótulo | RF-1, RF-10, RF-14 |
| `minimumSizeHint`: 6 veces `averageCharWidth()` de su letra de ancho, y una línea de su letra de alto, más los márgenes del contenido y `margin()` | Un número de píxeles: no crecería con la letra grande del sistema (D-10) | RF-2, RF-4 |
| `sizeHint`: el ancho del texto de una línea (el de RF-11 y RF-12), hasta 60 veces `averageCharWidth()`, nunca menos que el mínimo; el alto, el del mínimo | El ancho del texto entero, como `QLabel`: es lo que deja que la ventana crezca al ajustarse a su contenido | RF-3, RF-4, RF-5 |
| El texto de una línea se prepara una vez por cambio: (1) si el rótulo pintaría formato, se quitan las marcas; (2) se parte por los saltos de línea (`\n`, `\r`, U+2028 y U+2029), se quitan los trozos vacíos y se unen con « · »; (3) se corta con `elidedText` al ancho del contenido. Lo de (1) y (2) cambia solo con el texto; (3), con el texto, el ancho o la letra. Todo queda guardado hasta el cambio siguiente | Calcularlo en cada pintado: 100 ms por pintado con un texto enorme, y la barra se pinta a menudo | RF-6, RF-7, RF-11, RF-12, NF rendimiento |
| «Pintaría formato» es lo que haría un `QLabel` con su `textFormat()`: `RichText`, siempre; `PlainText`, nunca; `AutoText` (el de partida), si `Qt.mightBeRichText` lo dice; `MarkdownText`, las marcas de Markdown, con `QTextDocumentFragment.fromMarkdown` | Una regla propia («si hay un `<`»): «a < b» perdería su texto, y el rótulo no se comportaría como uno corriente | RF-12 |
| El rótulo pinta él (`paintEvent`): el texto cortado, con `style().drawItemText`, en `contentsRect()` menos `margin()`, con su `alignment()` y su paleta, y el papel `WindowText` en el estado habilitado o no. Lo que pinta el `QLabel` (el marco de su hoja) se conserva: primero el marco, después el texto | Dar a la base el texto cortado y dejar que pinte: `text()` devolvería el cortado (contra RF-10) | RF-6, RF-13 |
| Se rehace el corte en `resizeEvent`, y el texto de una línea y los tamaños en `changeEvent` con `FontChange` o `StyleChange` (cambio de tema o de hoja), con `updateGeometry()` | Escuchar el cambio de tema de `ogr_ui.themes`: el rótulo tendría que quitarse de la lista al destruirse (regla 5), y el evento ya llega | RF-7 |
| `setText` no se reemplaza. El rótulo nota el cambio al medirse o pintarse: compara `text()` y `textFormat()` con los de lo guardado, y si no son los mismos, lo rehace. `QLabel.setText` ya llama a `updateGeometry()` y a `update()` | Reemplazar `setText`: no se enteraría de un cambio que no pase por Python (`setNum`, `clear`, o un `setText` desde C++) | RF-5, RF-7, RF-10 |
| Sin interacción con el texto (`setTextInteractionFlags(Qt.NoTextInteraction)`) | Dejar la de partida de `QLabel`: con un texto con marcas, el ratón por encima le haría crear y maquetar el documento entero (fuera de alcance: enlaces, texto seleccionable) | NF rendimiento |
| La ayuda emergente se compone al pedirse (`event` con `QEvent.ToolTip`) y se enseña con `QToolTip.showText`. `toolTip()` y `setToolTip()` siguen siendo los del programa | Escribir la compuesta con `setToolTip`: `toolTip()` devolvería el texto del rótulo y no el del programa, y cada cambio de texto o de ancho tendría que reescribirla | RF-8, RF-9 |
| La ayuda compuesta, en HTML: el texto entero sin marcas, escapado con `Qt.convertFromPlainText` (sus saltos, como `<br>`), y debajo la del programa: tal cual si es formato, escapada si no. Sin texto cortado y sin ayuda del programa, no se enseña nada y se cierra la que hubiera | Unirlas como texto plano: Qt decide por su cuenta si una ayuda es formato, y un texto con «<» la cambiaría | RF-8, RF-9 |
| El límite de RF-15, sobre el texto entero sin marcas, línea a línea: las 20 primeras. Cada una se corta con `elidedText` en la letra de `QToolTip.font()` al ancho disponible de la pantalla del rótulo (`screen().availableGeometry()`) menos 32 px de márgenes de la ayuda. Si quedan líneas, una más con «…». La ayuda del programa va debajo, entera | Limitar por caracteres: la pantalla y la letra deciden lo que cabe, no los caracteres | RF-15 |
| Dos métodos de lectura, para los tests y para el programa: `shown_text()`, el texto que se pinta (cortado o no), y `shown_tool_tip()`, la ayuda que se enseñaría en este momento (`""` si ninguna) | Que los tests pinten en una imagen y la comparen: dependería de la letra de cada plataforma | RF-6–RF-9, RF-15 |

## Módulos

Dentro de `ogr_ui`, sin importar el núcleo ni ningún programa:

- `ogr_ui/widgets/status_label.py` — `StatusLabel`, nuevo.
- `ogr_ui/widgets/__init__.py` — la exporta.
- `ogr_ui/i18n/es.py` — nada: el rótulo no tiene textos suyos.
- `ogr_ui/__init__.py` y `pyproject.toml` — 0.2.2.dev0 al empezar y 0.2.2 al etiquetar.
- `docs/changelog/CHANGELOG_v0.2.2.md`, `docs/consumidores.md` y la tabla «Estructura» de
  `AGENTS.md` (la fila de `ogr_ui/widgets/`).

## Interfaces

Lo que el programa ve es un `QLabel`, con dos lecturas más. Desde SupraBlock, por ejemplo:

```text
from ogr_ui.widgets import StatusLabel

self._overturn = StatusLabel()
self._overturn.setStyleSheet("color: %s;" % theme_color("warning"))
self._overturn.setToolTip(tr("Blocks that overturn"))
self.statusBar().addPermanentWidget(self._overturn)
...
self._overturn.setText("\n".join(notes))   # 10 000 avisos: la ventana no se mueve
self._overturn.text()                      # los 10 000, enteros
self._overturn.shown_text()                # «Bloque 3 vuelca · Bloque 7 vu…»
self._overturn.shown_tool_tip()            # las 20 primeras, «…», y «Blocks that overturn»
```

El texto, el estilo y la ayuda los da y los traduce el programa. El rótulo no sabe de qué programa
es.

## Diseño

- **D-1**: es un `QLabel`, y se usa como él: el mismo texto, el mismo estilo, la misma ayuda.
- **D-2**: no lleva color propio. Pinta con la paleta del widget, que pone el tema o la hoja del
  programa; se prueba en los dos temas.
- **D-6**: no lleva textos propios, así que nada va a `ogr_ui/i18n/es.py` y el censo no cambia. Los
  dos idiomas no hacen falta en los tests: el rótulo no traduce nada. Se prueba con un texto en
  español con tildes para que el corte no parta un carácter.
- **D-10**: los tamaños se miden en caracteres de su letra; el lector de pantalla lee el texto
  entero (RF-14).
- **La barra corta con «…» y da el texto entero**: el corte de RF-6 y la ayuda de RF-8 y RF-15.

## Compatibilidad

**Compatible** (0.2.2). Nada de lo que hay cambia. `StatusLabel` es nueva, y un programa que no la
usa no nota nada. `ElidingStatusBar` y `OgrStatusBar` quedan como están.

## Estrategia de tests

`tests/test_status_label_v022.py`, con un `QMainWindow` del test y su `ElidingStatusBar`:

- **La ventana no crece** (RF-2–RF-5): el ancho mínimo y el tamaño preferido de la ventana son los
  mismos con un texto de 10 caracteres y con uno de 1 000 000; tras `adjustSize()`, la ventana no
  pasa del ancho preferido con el texto corto más el tope de 60 caracteres; el ancho no cambia al
  cambiar el texto con la ventana a la vista. Con un `QLabel` corriente en su lugar, el mismo test
  falla: es el control.
- **Los tamaños del rótulo** (RF-2–RF-4): el mínimo es 6 caracteres medios y el alto una línea,
  con un texto vacío y con uno enorme; el preferido, el del texto corto y el tope con uno largo.
  Con la letra al doble, los dos se doblan (D-10).
- **El corte** (RF-6, RF-7): un texto que no cabe acaba en «…» y empieza como el entero; al
  ensanchar el rótulo hasta que cabe, se ve entero; al cambiar la letra, se vuelve a cortar.
- **El texto** (RF-10–RF-12): `text()` devuelve lo dado, con marcas y saltos; los saltos se ven
  como « · », sin trozos vacíos; `<b>FS 1.05</b>` se ve «FS 1.05»; `a < b` tal cual; con
  `PlainText` las marcas se ven; un texto de solo marcas es vacío.
- **La ayuda** (RF-8, RF-9, RF-15): las cuatro combinaciones (cortado o no, con ayuda del programa
  o sin ella); `toolTip()` sigue siendo la del programa; 21 líneas dan 20 y «…»; 20 justas, sin
  «…»; una línea más ancha que la pantalla, cortada; un evento de ayuda real enseña la compuesta.
- **El color y el lector de pantalla** (RF-13, RF-14): la paleta con la hoja de `warning`, en los
  dos temas; el nombre accesible sin marcas y el que pone el programa.
- **La barra**: el mensaje temporal de `ElidingStatusBar` sigue cortándose donde empieza el
  rótulo.
- **Rendimiento** (NF): dar 1 000 000 de caracteres y pintar, en menos de 400 ms.
- **Plataformas**: lo que depende de la letra (dónde se corta, los píxeles) se mide con la métrica
  del propio rótulo, no se fija; la CI en las tres.
- **Regla 5**: el tema y la hoja de estilo se restauran; ventanas y rótulos son del test y se
  borran.
- **Las de siempre**: el censo de textos sin cambios, `test_layering_v010`, cabeceras y versión.

## Riesgos

- **Que la letra de la plataforma sin pantalla dé `averageCharWidth()` raro**: los tests miden con
  la métrica del rótulo y no con números fijos.
- **Que `QToolTip` corte o envuelva distinto en macOS**: los tests comprueban lo que se compone
  (`shown_tool_tip`), no cómo lo pinta cada sistema; un evento real solo comprueba que se enseña.
- **Que un programa ponga `setWordWrap(True)`**: el rótulo es de una línea (RF-4). Lo dice el
  docstring; el tamaño no cambia aunque lo ponga.
