# Plan 022 — Una tabla de números aceptada sin tocarla no cambia ninguno

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| `number_cell` y `cell_number`, con los nombres de Slip2D, y su `NumberCellDelegate` | Nombres propios: Slip2D tendría que cambiar los suyos al adoptarlo | RF-1–RF-4 |
| El número va en la celda, con el texto con el que se enseñó | Comparar solo textos: quien escribe 0.3333 sobre un 1/3 quiere 0.3333 | RF-1, RF-2, RF-3 |
| `number_cell` recibe lo guardado y, si es otra cosa, lo enseñado; `cell_number` recibe la conversión | Lo de Slip2D, un solo número en la unidad de la tabla: ida y vuelta por la unidad puede cambiar el último bit, y OGR-CoreBlock, SupraBlock e InfraBlock convierten al leer | RF-5 |
| Los papeles de la celda, lejos de `UserRole` | `UserRole` y el siguiente, como Slip2D: SupraBlock guarda ahí la distribución de una carga, e InfraBlock su valor | RF-7 |
| La coma, rechazada | Leerla como punto, como Slip2D: lo prohíbe la spec 005 | RF-6 |

## Módulos

- `ogr_ui/widgets/number_box.py`, `ogr_ui/widgets/__init__.py`.

## Compatibilidad

Compatible: funciones nuevas. Una celda que no guarda número se abre y se escribe como en la 0.2.11.

## Estrategia de tests

`tests/test_number_cells_v0212.py`: los números se comparan con `==`, sin tolerancia, contra los que se pusieron; y un
caso con el teclado en una tabla real, en el orden de la vista.

## Riesgos

- Cada escritura cambia el texto y suelta el número: una tabla que escucha `itemChanged` puede oír dos avisos. Al último,
  la celda ya dice lo escrito.
