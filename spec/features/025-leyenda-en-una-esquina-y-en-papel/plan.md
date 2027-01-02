# Plan 025 — La leyenda sobre una esquina de la vista, y en papel

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Los nombres y argumentos de OGR Slip2D | Otros: Slip2D los tendría que cambiar en su código y en sus tests sin ganar nada | RF-1, RF-4, RF-5, RF-6 |
| Una sola rutina de pintado, que recibe la tinta y el papel | Otra para imprimir: acabarían diciendo cosas distintas (D-12) | RF-6, RF-10 |
| La leyenda se mueve dentro de la vista hasta que quepa; si no cabe, empieza donde empieza la vista | Encogerla por debajo de 180 px: las etiquetas se montan. Esconderla: el lector no sabría que existe | RF-7 |
| Donde cabe, la posición de Slip2D | Otra separación: cambiaría su dibujo sin que nadie lo pida | RF-1, RF-2 |
| El filtro de eventos no da por hecho que la leyenda siga entera | Quitarlo al destruirse: el recolector la vacía antes de avisar, y ese es el error que se vio | RF-9 |

## Módulos

- `ogr_ui/widgets/legend.py`.

## Compatibilidad

Compatible. En un panel, el mismo dibujo que la 0.2.12.

## Estrategia de tests

`tests/test_legend_corner_v0213.py`: posiciones medidas desde los bordes de la vista; imágenes comparadas enteras. Aparte, fuera de
la suite, el dibujo contra el de la 0.2.12 (panel) y el de Slip2D (esquinas y papel), con las mismas bibliotecas.

## Riesgos

- La leyenda y la vista se guardan una a la otra, así que solo las borra el recolector: es el caso del test de RF-9.
