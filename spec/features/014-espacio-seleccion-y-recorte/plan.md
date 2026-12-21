# Plan 014 — En la entrada X,Y el espacio separa; lo rechazado, seleccionado; el mensaje, recortado cuando cambia su sitio

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código

- `point_entry._pair(body)` parte el cuerpo por la coma y exige dos piezas; `read_number` acepta blancos solo
  alrededor del número, así que «5 303» no es un número y «264,5 303» se sigue rechazando sin tocar nada más.
- La copia de InfraBlock (`ogr_infrablock/gui/point_entry.py`) escribe la coma entre los dos números y llama a
  `read_point`; aquí no hace falta el rodeo: basta con que `_pair` parta por blancos cuando no hay coma.
- `ElidingStatusBar.message_room` usa `findChildren(QWidget, "", Qt.FindDirectChildrenOnly)`: en PySide6 6.12.0 da
  solo los hijos sin nombre (comprobado). `self.children()` con `isWidgetType()` da todos.
- El recorte vive en `_show`; `resizeEvent` ya sabe volver a recortar con el tiempo que queda (`_until`). Lo que
  falta es llamarlo cuando un hijo se mueve, cambia de tamaño, se enseña o se oculta.
- Qt puede mandar `ChildAdded` desde el constructor de `QStatusBar`, antes de que `__init__` ponga `_full`: lo que
  responde a un evento lee los atributos con valor por defecto.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| `_pair` parte por la coma si hay alguna y, si no, por blancos (`str.split()`); en los dos casos exige dos piezas | Escribir la coma y volver a leer (la copia de InfraBlock): da lo mismo con un paso más | RF-1–RF-3 |
| Nueva clave del motivo y de la ayuda, con su español; las de la 0.2.0 salen de `es.py` | Conservar las viejas: el motivo diría solo la coma | RF-4 |
| En `_CoordInput._submit`, al rechazar, `selectAll()` y `setFocus()` | Vaciar la entrada: D-7 pide que lo rechazado se quede para corregirlo | RF-5 |
| `message_room` recorre `self.children()` con `isWidgetType()` | `findChildren(QWidget, options=…)`: igual de bueno, pero depende de cómo PySide6 trate el nombre | RF-6 |
| Un filtro de eventos en cada hijo widget (los que hay y los que llegan, por `childEvent`), que con `Move`, `Resize`, `Show` o `Hide` llama a `fit_message()`; este recorta otra vez con el tiempo que queda solo si el recorte cambia; `resizeEvent` lo usa también | Un temporizador que mire la barra: gasta y llega tarde | RF-7, RF-8 |

## Módulos

- `ogr_ui/point_entry.py` — `_pair`, `WRITE_A_POINT` y el docstring.
- `ogr_ui/widgets/status_bar.py` — `_CoordInput` (ayuda, selección) y `ElidingStatusBar` (`message_room`,
  `fit_message`, `childEvent`, `eventFilter`).
- `ogr_ui/i18n/es.py` — el español del motivo y de la ayuda nuevos.
- `spec/constitution/referencias-de-diseno.md` — D-7 enmendado.

## Interfaces

```text
read_point("264.5 303")            # (264.5, 303.0)
read_point("@13 0", (1, 1))        # (14.0, 1.0)
read_point("264,5 303")            # PointEntryError(WRITE_A_POINT)
ElidingStatusBar.fit_message()     # recorta otra vez el mensaje al sitio de ahora, si cambia
```

## Compatibilidad

Compatible: lo que se leía da el mismo punto. Cambian dos claves de `tr()` (el motivo y la ayuda), que traduce este
paquete.

## Estrategia de tests

- `tests/test_space_separates_v027.py`: lo que se lee con espacio (absoluto, relativo, tabulador, signos), lo que se
  sigue rechazando, el motivo y la ayuda en los dos idiomas, y la entrada de una barra: lo leído se entrega y lo
  rechazado se queda seleccionado entero con el foco (en `offscreen` el foco se comprueba con la ventana activa, o se
  dice).
- `tests/test_status_bar_v010.py` y `tests/test_coordinate_comma_v020.py`: lo que esperaba que «1.5 2.5» se rechazase
  pasa a esperarlo leído, con un comentario de la spec 014.
- `tests/test_eliding_bar_v027.py`: un rótulo permanente con nombre recorta el mensaje; un rótulo que crece, que se
  enseña, que se oculta o que se añade después lo vuelve a recortar con el tiempo que le queda; sin cambio no se vuelve a
  poner; sin mensaje, nada.

## Riesgos

- El filtro de eventos de cada hijo podría recortar a menudo: solo pone el mensaje cuando el recorte cambia.
