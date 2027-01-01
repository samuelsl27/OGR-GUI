# Plan 021 — El motivo de una entrada en gris se lee entero

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| El filtro que ya hay atiende también el evento de la ayuda y lee el mismo `statusTip` | `QMenu.setToolTipsVisible`: sacaría también la ayuda de las entradas activas, y habría que escribir el motivo dos veces | RF-1, RF-3 |
| Texto enriquecido, con el motivo escapado | Texto plano: Qt no parte sus líneas, y el motivo saldría en una más ancha que la pantalla | RF-2 |
| La ayuda vale para el rectángulo de la entrada | Sin rectángulo: seguiría puesta al pasar a la entrada de al lado | RF-1, RF-3 |

## Módulos

- `ogr_ui/disabled_reasons.py`.

## Compatibilidad

Compatible.

## Estrategia de tests

`tests/test_reason_tooltip_v0212.py`, con una ventana real, la barra de la suite y el evento que manda Qt. El primer
test comprueba antes la premisa: que la barra corta el motivo.

## Riesgos

- Ninguno conocido: el filtro solo se queda con el evento de una entrada en gris con motivo.
