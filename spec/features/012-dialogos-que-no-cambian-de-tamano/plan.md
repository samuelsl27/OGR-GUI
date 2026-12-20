# Plan 012 — Diálogos que no cambian de tamaño cuando cambia su contenido

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código

- Las dos copias de los programas (`ogr_suprablock/gui/steady_dialogs.py` e `ogr_infrablock/gui/steady_dialogs.py`)
  exponen los mismos nombres: `SteadyScrollArea` y `hold_buttons(dialog, body, at_least, …)`. La de InfraBlock es la
  de SupraBlock más las páginas de las pestañas y `reserve`. Sus llamadas pasan `at_least` en posición
  (`hold_buttons(self, self.stack, QSize(520, 340))`) y `reserve` por nombre.
- Las dos usan como tamaño de partida por defecto el de `EditorDialog` de OGR-CoreBlock (480 × 320): un número de un
  programa (regla 10).
- `EditorDialog` llama a `open_at_content_size` en su `showEvent`, que pone `hold_wrapped_height`. Un filtro de eventos
  se llama antes que el `showEvent` del widget, así que, si un programa deja las dos cosas, la guarda del texto partido
  se instala **después** de fijar el mínimo y, con cada recálculo, lo bajaría al que pide el diseño con la zona ya
  congelada (RF-19). Las copias lo evitan saltándose `open_at_content_size` (`_sized = True`).
- `QLayout.replaceWidget` busca en los diseños anidados y devuelve `None` sin tocar nada si no encuentra el widget, y
  reparenta el nuevo solo cuando lo encuentra.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Los nombres de las copias: `SteadyScrollArea` y `hold_buttons(dialog, body, at_least=QSize(0, 0), reserve=())`, en `ogr_ui.dialog_size`. Un programa solo cambia el `import` | Nombres nuevos: obligarían a cambiar cada llamada; una subclase de `QDialog`: los programas ya tienen sus clases de diálogo | RF-7, RF-14 |
| El tamaño de partida por defecto es 0 × 0: el de 480 × 320 lo pasa OGR-CoreBlock en `EditorDialog` | 480 × 320 por defecto: un número de un programa (regla 10) | RF-13 |
| `SteadyScrollArea`, como las copias: `need()` calcula lo de RF-1 y RF-3 como `qSmartMinSize`; `sizeHint` sin el tope de `QScrollArea`; `freeze()` guarda el ancho de `need()` y `min(alto, 4 líneas)`; `widgetResizable`, sin marco, y ni el contenido ni la vista rellenan su fondo | Calcular el mínimo una vez al meter el contenido: aún no está pulido | RF-1–RF-6 |
| El diálogo se mide en el primer `Show`, con un hijo `QObject` que filtra sus eventos y se encuentra por nombre, sin referencia de Python al diálogo (como `_WrappedHeight`, D310); recuerda que ya midió | Medir al llamar a `hold_buttons`: el contenido aún no está pulido y las pestañas piden más después de enseñarse | RF-9, RF-12, RF-13, RF-18 |
| Antes de medir: `sendPostedEvents(None, LayoutRequest)` dos veces; con pestañas, el diálogo al tamaño de apertura, `activate()`, cada página enseñada con las señales de su `QTabWidget` bloqueadas y la pestaña de antes devuelta; repetido mientras crezca el mínimo del contenido, 3 veces como mucho; `invalidate()` del diseño antes de medir (una `QScrollArea` no oye que su contenido cambie de mínimo) | `processEvents()`: pinta y deja correr temporizadores del programa | RF-9–RF-11 |
| El mínimo se fija pasando por `setMinimumSize(0, 0)`: Qt marca un mínimo como puesto a mano solo si cambia de valor, y el diseño acaba de poner ese mismo | Ponerlo directamente: el diseño lo seguiría cambiando | RF-12, RF-15, RF-16 |
| Apertura: `sizeHint` del diálogo, no menor que `at_least` ni que el mínimo, con el alto del texto partido a ese ancho, más la reserva de `reserve` (una línea y el espaciado del diseño por cada etiqueta oculta o vacía); el alto, no más que el área disponible; el ancho, el de la pantalla salvo que el mínimo pida más | Sumar la reserva al mínimo: el diálogo no se podría encoger hasta su contenido | RF-13, RF-14, RF-17 |
| `_WrappedHeight.hold` no hace nada si su ventana tiene la medida de `hold_buttons` | Quitar el filtro al medir: `open_at_content_size` lo volvería a poner | RF-19 |
| Antes de tocar el diálogo: sin diseño, o con una medida ya puesta, `ValueError`; la zona se crea sin padre y, si `replaceWidget` no encuentra el widget, se borra y `ValueError`. El texto del error es para el programador, en inglés y sin `tr()`, como los demás `ValueError` del paquete | Comprobar después: el diálogo quedaría con un hijo de más | RF-8, RF-21 |
| `open_at_content_size`, `hold_wrapped_height` (salvo RF-19, que solo aplica a un diálogo con `hold_buttons`), `WrappingCheckBox` y `VerticalScrollArea` no cambian | — | RF-20 |

## Módulos

Dentro de `ogr_ui`, sin importar el núcleo ni ningún programa:

- `ogr_ui/dialog_size.py` — `SteadyScrollArea`, `hold_buttons` y lo que los sostiene; la condición de RF-19 en
  `_WrappedHeight`.
- Ningún texto nuevo en `ogr_ui/i18n/es.py`.

## Interfaces

```text
scroll = hold_buttons(dialog, body, at_least=QSize(480, 320), reserve=(reason_label,))
```

`body` es un widget ya puesto en el diseño de `dialog` (a cualquier profundidad); el motivo y los botones quedan
fuera. Devuelve la `SteadyScrollArea`, cuyo `widget()` es `body`. OGR-CoreBlock, en `EditorDialog.__init__`, después
de su diseño: `self.scroll = hold_buttons(self, editor, QSize(480, 320), reserve=self.reason_label)`, y deja de llamar
a `open_at_content_size` en `showEvent`.

## Compatibilidad

Compatible: nada de la 0.2.5 cambia para quien no llama a `hold_buttons`. Las copias de los programas pueden convivir
con la pieza (el nombre de su objeto medidor es otro) mientras la quitan.

## Estrategia de tests

- `tests/test_steady_dialogs_v026.py`, con diálogos de prueba hechos con Qt solo: pestañas anidadas y una página que
  pide más ancho la primera vez que se enseña, listas que enseñan filas, casillas, opciones, una nota partida, un
  motivo; recorridos como en los tests de SupraBlock e InfraBlock (tamaño del diálogo y posición de OK), al tamaño de
  apertura y encogidos al mínimo, con los textos por `tr()` en inglés y en español.
- Cada defecto con su control: el mismo diálogo con `open_at_content_size` crece o mueve OK.
- La letra de la interfaz con `interface_fonts`; los diálogos borrados, el idioma y el tema devueltos (regla 5).
- La evidencia de los programas (criterio de finalización), fuera de la suite: los tests de diálogos de SupraBlock e
  InfraBlock con un arranque que sustituye su copia por la pieza, desde una carpeta temporal, sin tocar sus
  repositorios.

## Riesgos

- Un diálogo enseñado sin pantalla (offscreen) mide con la pantalla virtual de 800 × 600 o la que dé la plataforma:
  el caso de «más alto que la pantalla» se construye a partir de su alto disponible, no de un número fijo.
- Las páginas visitadas con las señales bloqueadas: un programa que construye una página al recibir `currentChanged`
  no la verá medida. Es lo que pide InfraBlock (RF-11); queda dicho en la documentación de la función.
