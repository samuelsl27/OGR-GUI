# Plan 016 — La casilla numérica dice por qué rechaza, y lo que muestra es lo que vale

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Las reglas en `NumberBox.validate`, que ya decide qué entra; el aviso, con `QToolTip` bajo la casilla y solo si se ve | Un rótulo fijo en cada diálogo: cada programa tendría que ponerlo | RF-1, RF-2, RF-4 |
| La señal se emite y el aviso se llama directamente | Conectar la señal a una `lambda` (Slip2D): un ciclo de referencias que acaba en el recolector de otro hilo (`gc_guard`) | RF-1 |
| Un número cabe en los decimales si, escrito con ellos por `format_number`, se lee igual | La tolerancia relativa de Slip2D: deja pasar decimales en números grandes | RF-4, RF-5 |
| El signo se mira en el texto, no en el valor | Por el valor (Slip2D): `-0` pasa por positivo | RF-3 |
| La científica guarda en Qt con la precisión máxima (323 decimales) y lleva su cuenta de decimales; `decimals()`, `setDecimals()` y `setValue()` la usan | Dejar que Qt redondee a decimales absolutos: 0.00012345 pasa a 0 | RF-5, RF-7 |
| Un valor igual a un extremo del rango siempre cabe | Redondear también los extremos: el máximo redondeado podría quedar fuera del rango | RF-7, RF-9 |
| Intro sobre lo no aceptable: interpreta, selecciona, emite `editingFinished` (como Qt) y se queda la tecla | No emitirla (Slip2D): un programa que guarda con ella no se entera de la corrección | RF-8 |
| `PreciseNumberBox` en el mismo módulo, con `exact_text` en `ogr_ui.numbers` | Un parámetro más de `NumberBox`: tres modos en una clase | RF-13 |
| `ask_number` con un diálogo propio, `NumberPrompt`, y OK apagado mientras el número no vale | `QInputDialog.getDouble` con el locale por defecto cambiado (Slip2D): lo prohíbe RF-12 de la spec 005 y no sigue las reglas de la casilla | RF-10, RF-15 |
| `keep_value` y `kept_value`, funciones sobre cualquier casilla | Métodos de `NumberBox`: no servirían para `QSpinBox` | RF-12, RF-14 |

## Módulos

- `ogr_ui/numbers.py`: `exact_text`.
- `ogr_ui/widgets/number_box.py`: todo lo de la casilla y las celdas.
- `ogr_ui/dialogs/number_prompt.py`: `NumberPrompt` y `ask_number`.
- `ogr_ui/dialogs/contour_options_dialog.py`, `ogr_ui/dialogs/snap_dialog.py`: cargar y leer con `keep_value`.
- `ogr_ui/testing/texts.py`: `ask_number` en el censo.
- `ogr_ui/i18n/es.py`: cuatro textos.

## Interfaces

```text
from ogr_ui.widgets import (NumberBox, PreciseNumberBox, NumberCellDelegate,
                            number_columns, keep_value, kept_value)
from ogr_ui.dialogs.number_prompt import ask_number

box.comma_refused                                  # señal
number_columns(tabla, 0, 1)
keep_value(box, 9.80665); kept_value(box)          # 9.80665 mientras no se edite
valor, ok = ask_number(ventana, tr("Radius"), tr("Radius (m):"), 1.0, 0.0, 100.0, 3)
```

## Compatibilidad

Compatible. `NumberBox()` se construye y se usa igual. En la científica, que nadie usa, cambia el redondeo de lo que
pone el programa (RF-7).

## Estrategia de tests

- `tests/test_number_box_v028.py`: la casilla, la exacta, las celdas, el número suelto y el censo, tecla a tecla.
- `tests/test_keep_values_v028.py`: `keep_value`, `kept_value` y los dos diálogos.
- Cada uno, contra la v0.2.7 exportada: tiene que fallar.
- El idioma, el locale por defecto y el portapapeles vuelven a su sitio (regla 5).
- `NumberPrompt` se prueba sin `exec()`.

## Riesgos

- Las subclases de los programas (`ValueBox`, `AngleBox`, `PercentBox` de OGR-CoreBlock): sus suites, contra este árbol.
