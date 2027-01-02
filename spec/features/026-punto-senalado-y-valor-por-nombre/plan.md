# Plan 026 — Un punto señalado en una gráfica, y un valor por nombre

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Los nombres y argumentos de OGR Slip2D (`mark`, `show_value_chart`) | Otros: cambiarían sus llamadas sin ganar nada | RF-1, RF-4 |
| La leyenda de la gráfica sale también si solo el punto tiene etiqueta | Escribirla junto al punto: taparía la curva | RF-2 |
| Un valor no finito se trata como el que falta | Rechazarlo: un método que no converge no es un error del programa que pinta | RF-5 |
| La ventana y la figura se preparan en un solo sitio para las dos gráficas | Repetirlo, como Slip2D | RF-3, RF-6 |

## Módulos

- `ogr_ui/xy_chart.py`.

## Compatibilidad

Compatible. El argumento nuevo va el último; sin él, el mismo dibujo que la 0.2.12.

## Estrategia de tests

`tests/test_value_chart_v0213.py`: lo que hay en los ejes de Matplotlib. Aparte, fuera de la suite, el dibujo contra el de la 0.2.12 y
el de Slip2D.

## Riesgos

Ninguno conocido.
