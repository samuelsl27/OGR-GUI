# Plan 017 — Un botón de texto se ve como un botón

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer y medir

- Las dos hojas dan a `QToolButton` un borde de 1 px transparente: el sitio ya está, solo falta el color. Por eso
  ningún botón cambia de tamaño (RF-5).
- Un selector de Qt lee las propiedades del botón. `[text]` no casa con un texto que nadie ha puesto, pero sí con el
  que se puso vacío; `[text=""]`, al revés. Hacen falta los dos (RF-2).
- Qt da «solo icono» a un botón que no dice su estilo, y si no tiene icono enseña el texto: el estilo del botón no
  sirve para distinguirlos (RF-1).
- El borde de una acción dentro de un `QLineEdit` no lo pinta la hoja; las flechas de unas pestañas no tienen texto;
  los botones del calendario son `autoRaise` (RF-2).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Reglas en la hoja de cada tema | Un filtro de la aplicación, como la copia de InfraBlock: se ejecuta en cada evento, hay que instalarlo y hay que llamarlo al cambiar el tema | RF-1, RF-4 |
| Las reglas de las dos hojas salen de una función, con los colores como argumento | Escribirlas dos veces: son nueve selectores que tienen que ser los mismos | RF-1–RF-3 |
| Papel nuevo `button_border`: `#7f7f7f` y `#8a8a8a` | `muted`: 6,7 y 6,0, el borde pesa casi como el texto; `separator`: no llega a 3:1 | RF-1, RF-6 |
| Bajo el ratón, pulsado y marcado, el borde `selection_mark` | El que tenía el tema: baja de 3:1 en el claro | RF-3 |

## Módulos

- `ogr_ui/themes/__init__.py` — el papel y las reglas. Ningún texto nuevo.

## Compatibilidad

Compatible: 0.2.9. Se nota al mirar.

## Estrategia de tests

`tests/test_text_buttons_v029.py`: el borde medido en la imagen, en los dos temas y en cada estado; lo que no cambia,
comparado con la misma hoja sin las reglas; el tamaño; el cambio de tema; y en Windows, un proceso con la plataforma
`windows` y sus estilos.

## Riesgos

- Un test de un programa que compare píxeles o colores de un botón: lo dicen sus suites.
