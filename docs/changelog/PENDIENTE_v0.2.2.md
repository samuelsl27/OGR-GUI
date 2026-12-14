# OGR GUI 0.2.2 — sin publicar

Un cambio compatible, la [spec 008](../../spec/features/008-rotulo-que-no-ensancha/spec.md): **un
rótulo de la barra que no ensancha la ventana**. Lo avisó OGR SupraBlock el 2026-12-14
(`Block/Promps/2026_12_14_suprablock_avisa_ogr_gui_y_coreblock_barra_que_ensancha_y_procesos_huerfanos.md`,
defecto R01-36 de su revisión 01). Lo necesita también OGR InfraBlock, que tiene la misma barra. El
punto 2 del mismo aviso (los procesos de cálculo que sobreviven a un programa que termina de golpe)
es de OGR-CoreBlock: `ogr_ui` no lanza procesos.

## 1. Qué cambia

| Pieza | 0.2.1 | 0.2.2 |
|---|---|---|
| `ogr_ui.widgets.StatusLabel` (`ogr_ui/widgets/status_label.py`) | — | nueva: un `QLabel` de una línea cuyo tamaño no depende de su texto |
| `ogr_ui.widgets.status_label` | — | también `one_line`, `without_marks` y `elide`, las tres funciones con las que el rótulo prepara su texto |

Nada más cambia. `ElidingStatusBar` y `OgrStatusBar` siguen igual, y la barra de cada programa
también, mientras no use el rótulo.

Lo que hace el rótulo:

- **Su tamaño no depende del texto.**
  - El mínimo es de 6 caracteres medios de su letra.
  - El preferido es el ancho del texto en una línea, hasta 60 caracteres, y nunca menos que el
    mínimo.
  - El alto es una línea de su letra.
  - Los anchos se miden en caracteres de su letra, así que crecen con la letra grande del sistema.
- **Corta con «…»** todo lo que no cabe, desde el principio del texto. Si no cabe ni una letra,
  enseña solo «…». Vuelve a cortar cuando cambian el texto, el ancho o la letra.
- **Una línea**: cada tanda de saltos de línea (`\n`, `\r\n`, U+2028, U+2029) se ve como « · ».
  Los saltos del principio y del final no se ven.
- **Sin marcas**: quita las marcas de formato cuando un rótulo corriente pintaría el texto con
  formato, así que `<b>FS 1.05</b>` se ve «FS 1.05» y `a < b` se ve tal cual. Con
  `Qt.PlainText` las marcas se ven. Con `Qt.MarkdownText` se quitan las de Markdown.
- **Se usa como un `QLabel`**:
  - `text()` devuelve lo que dio el programa, con marcas y saltos.
  - Lo pintan la paleta y la hoja de estilo, como a un rótulo corriente, y deshabilitado pinta en
    gris.
  - El lector de pantalla lee el texto entero sin marcas, salvo que el programa le dé otro nombre
    accesible.
- **La ayuda emergente**:
  - Mientras el texto se ve cortado, la ayuda lo da entero, sin marcas y con sus saltos, y debajo
    pone la ayuda del programa.
  - Da como mucho 20 líneas, cada una cortada al ancho de la pantalla, y añade una línea «…» si hay
    más.
  - Mientras el texto se ve entero, la ayuda es la del programa, o ninguna.
  - `toolTip()` y `setToolTip()` siguen siendo los del programa.
- **Dos lecturas más**: `shown_text()` devuelve lo que se pinta y `shown_tool_tip()` la ayuda que se
  enseñaría ahora; `is_cut()` dice si el texto se ve cortado y `plain_text()` da el texto sin
  marcas. Sirven para los tests del programa.
- **Sin interacción con el texto**: el texto no se selecciona y no tiene enlaces.

## 2. Qué se encontró

- **Un rótulo permanente de la barra pide su texto entero como ancho mínimo, y la ventana lo
  hereda.**
  - `ElidingStatusBar` corta su mensaje temporal, pero no lo que se le añade con
    `addPermanentWidget`.
  - En SupraBlock la barra juntaba los avisos del vuelco, uno por muestra de un probabilista.
  - Con 10 000 muestras la ventana pedía 2 247 240 px. Windows no pudo crear la superficie
    (`CreateDIBSection failed`) y el proceso abortó (0xC0000409), con la pérdida del trabajo.
  - Con cinco juntas, sin probabilista, ya pedía 3 084 px.
- **Reproducido aquí** (2026-12-14, sin pantalla): una ventana con `ElidingStatusBar` y un `QLabel`
  permanente pide de ancho mínimo 230 px con 10 caracteres, 12 062 px con 1 000 y 1 200 158 px con
  100 000.
- **Fijar solo el mínimo no basta.**
  - Con el mínimo del rótulo fijo, como hace SupraBlock, el mínimo de la ventana se queda en 66 px.
  - Pero el tamaño preferido de la ventana sigue en 524 311 px con 10 000 avisos, así que una
    ventana que se ajusta a su contenido (`adjustSize()`) crece igual.
  - Por eso el rótulo limita también su ancho preferido (RF-3).
- **Una ayuda con el texto entero ocupa más que la pantalla** con los avisos de SupraBlock. La
  propietaria decidió limitarla a 20 líneas y al ancho de la pantalla (RF-15). El texto entero sigue
  en `text()`.
- **Cortar un texto enorme mide todo el texto.** `elidedText` tarda 96 ms con 1 000 000 de
  caracteres, y `horizontalAdvance` tarda 75 ms.
  - El rótulo calcula el corte una vez por cambio, no en cada pintado.
  - Mide solo un principio del texto, un carácter más largo que el ancho en píxeles: cuando ningún
    carácter mide menos de un píxel, Qt corta ese principio donde cortaría el texto entero.
  - Con eso, dar 1 000 000 de caracteres y pintarlos cuesta menos de 400 ms.
- **Con `Qt.RichText`, «a < b» no se ve entero, tampoco en un `QLabel`**: el HTML lo lee como el
  principio de una marca. El rótulo hace lo mismo que un `QLabel`. Con el formato de partida
  (`AutoText`), «a < b» no cuenta como formato y se ve tal cual.
- **Crear un widget antes que la aplicación es un error fatal de Qt**: el proceso acaba con
  0xC0000409, y Qt no escribe nada en la consola, tampoco fuera del runner. Pasó dos veces en los
  tests nuevos al correr uno de ellos solo: con un `QLabel()` de control escrito como argumento y
  con un rótulo suelto. Ahora los ayudantes del test crean la aplicación primero.
  - **Para OGR-Core (regla 6)**: en una corrida en serie, el runner de la suite se corta en el
    nombre de la clase, sin el del test, sin totales y sin código de salida. Se le avisa por escrito
    (`GUI/notas/2026_12_14_aviso_a_core_runner_muerte_en_serie.md`); aquí no se cambia nada.

## 3. Tests

`tests/test_status_label_v022.py` tiene 35 casos, con un `QMainWindow` del test y su
`ElidingStatusBar`, o con un rótulo suelto:

- **La ventana no crece**: el mínimo de la ventana es el mismo con 10 caracteres, con 200 y con
  1 000 000. El preferido para en el tope. Tras `adjustSize()`, la ventana mide lo mismo con 200
  caracteres que con 1 000 000. A la vista, la ventana no cambia de ancho con `setText`, `clear` ni
  `setNum`. **El control**: con un `QLabel` corriente, la ventana pide más de cien veces más.
- **Los tamaños**: el mínimo son 6 caracteres medios, el preferido el texto hasta 60, y el alto una
  línea, con un texto vacío, con uno corto, con uno enorme y con saltos de línea. Con la letra al
  doble, los dos crecen con ella.
- **El corte**:
  - Lo que se ve empieza como el texto entero y acaba en «…».
  - Más ancho enseña más, y luego el texto entero.
  - Con otra letra o con otro texto, vuelve a cortar.
  - Un texto en español con tildes no parte ningún carácter, en 53 anchos.
  - Con menos de 6 caracteres de sitio enseña lo que cabe, y con 1 px solo «…».
- **El pintado**:
  - Con la hoja del papel `warning`, el rótulo pinta en ese color en los dos temas, medido en los
    píxeles.
  - Deshabilitado, pinta con los colores deshabilitados.
  - El mensaje de `ElidingStatusBar` se sigue cortando donde empieza el rótulo.
- **El texto**: `text()` devuelve lo dado. Se comprueban los saltos, las marcas, `PlainText`,
  `RichText`, `MarkdownText` y el nombre accesible, el del rótulo y el del programa.
- **La ayuda**:
  - Las cuatro combinaciones de texto cortado o entero, con ayuda del programa o sin ella.
  - La ayuda del programa cambiada mientras el texto se ve cortado.
  - Las marcas de la ayuda del programa se conservan, y el texto con «<» va escapado.
  - Con 21 líneas da 20 y «…»; con 20, sin «…».
  - Una línea más ancha que la pantalla se corta.
  - Un evento de ayuda real enseña la ayuda compuesta, y con el texto entero la del programa.
- **1 000 000 de caracteres**, dados y pintados, en menos de 400 ms.

## 4. Qué tiene que hacer un programa

Nada, si no lo quiere. Para usarlo en un rótulo de la barra cuyo texto puede crecer:

```python
from ogr_ui.widgets import StatusLabel

notes = StatusLabel()                                    # en lugar de QLabel()
notes.setStyleSheet("color: %s;" % theme_color("warning"))
notes.setToolTip(tr("Blocks that overturn"))             # va debajo del texto entero
status_bar.addPermanentWidget(notes)
notes.setText("\n".join(lines))                          # la ventana no se mueve
```

- **El texto y la ayuda los traduce el programa**; el rótulo no tiene textos suyos.
- **Para leer en un test lo que se ve**: `shown_text()` y `shown_tool_tip()`. `text()` es el texto
  entero.
- **El rótulo es de una línea.** No hace falta `setWordWrap`, que no cambia su tamaño.
- **OGR-CoreBlock** sube la fijación de su extra `[gui]` a `v0.2.2`.
- **OGR SupraBlock y OGR InfraBlock** lo reciben con la etiqueta siguiente de OGR-CoreBlock
  (decisión de la propietaria del 2026-12-06).
  - **SupraBlock** cambia su `StatusLabel` (`ogr_suprablock/gui/status_labels.py`) por la de
    `ogr_ui` y quita su copia. `NotesLabel` («N avisos», pulsable) se queda en SupraBlock, y puede
    apoyarse en la de `ogr_ui`.
  - **InfraBlock** cambia por ella los rótulos de su barra cuyo texto crece
    (`ogr_infrablock/gui/main_window.py`).
- **OGR FEM2D**: nada. Lo puede usar en cualquier rótulo de su barra cuyo texto crezca.
