# Plan 020 — Un campo constante, de un color; y solo los modos que se dibujan

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| La comparación relativa de Slip2D, 1e-9 | Una tolerancia absoluta: 1e-9 es ruido en una altura de 25 m y es el dato en una permeabilidad | RF-1, RF-2 |
| El programa declara los modos que **no** dibuja, cada uno con su motivo | La lista de los que dibuja y un motivo para el resto: en la vista 3D, *Off* y *Lines* faltan por causas distintas, y un modo nuevo quedaría fuera sin decirlo nadie | RF-3 |
| Lo declara `ContourField` | `has_iso_lines(field)` como en Slip2D: pregunta por la clave de un campo de un programa (regla 10) | RF-3 |
| Lo mal declarado se rechaza al construir el campo, como `fit_percentile` | Al abrir el diálogo: el error saldría lejos de donde está | RF-4 |
| Si el modo guardado no se dibuja, el de partida del campo | Siempre *Filled*, como Slip2D: un programa puede no dibujarlo | RF-6 |
| El motivo como texto enriquecido | Texto plano: Qt no parte sus líneas, y un motivo largo no cabe en la pantalla (lo encontró Slip2D, D519) | RF-5 |

## Módulos

- `ogr_ui/contours.py` — la comparación de `fit_to`; el campo nuevo de `ContourField`.
- `ogr_ui/dialogs/contour_options_dialog.py` — los modos del campo elegido.

## Compatibilidad

Compatible. El argumento nuevo va el último y por defecto no cambia nada.

## Estrategia de tests

`tests/test_constant_field_v0212.py` y `tests/test_contour_modes_v0212.py`. El color de cada valor se compara con el de
los otros, no con un rango copiado del código; lo que no cambia, con los límites escritos a mano.

## Riesgos

- Un programa que compare la escala de un campo casi constante: lo dice la suite de OGR-CoreBlock.
