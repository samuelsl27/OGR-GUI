# Plan 018 — El borde de los botones y de los campos se ve

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Cambiar los colores donde ya están en las dos hojas; un test comprueba que son los de los papeles | Reglas al final de la hoja, como en la 017: allí hacían falta selectores nuevos; aquí las reglas ya existen, y habría dos sitios que dicen el color de un botón | RF-1–RF-4, RF-6 |
| `field_border`, con los mismos colores que `button_border` | Un solo papel: un papel se nombra por su uso, y un campo no es un botón | RF-2, RF-6 |
| El foco, más oscuro en el claro y más claro en el oscuro, con papel propio | `selection_mark`: 1,26:1 con el borde nuevo en el claro; el foco se vería menos que antes | RF-4 |
| | Un borde de 2 px: `ValueBox` pone el suyo de error, de 1 px, mientras se teclea, y la casilla cambiaría de alto | RF-4, RF-5 |
| El botón por defecto, en `selection_mark` | `focus_border`: no es lo mismo ser el botón por defecto que tener el foco | RF-3 |

## Módulos

- `ogr_ui/themes/__init__.py`. Ningún texto nuevo.

## Compatibilidad

Compatible: 0.2.10. Se nota al mirar.

## Estrategia de tests

`tests/test_borders_v0210.py`: el borde medido en la imagen de cada control y estado, sobre la ventana y dentro de una
pestaña, en los dos temas; el foco; los tamaños; y en Windows, un proceso con la plataforma `windows` y sus estilos.

## Riesgos

- Un test de un programa que mire el color de un borde: lo dicen sus suites.
