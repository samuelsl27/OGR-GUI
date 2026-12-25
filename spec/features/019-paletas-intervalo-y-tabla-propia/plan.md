# Plan 019 — Más paletas, el intervalo por su tamaño y una tabla de colores propia

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| La tabla de cada autor, entera y a 8 bits por canal, en un módulo propio sin Qt | Unos pocos puntos, como «Viridis»: no serían los colores publicados | RF-1 |
| | Leerlas de Matplotlib: no trae Batlow, y el motor de contornos dejaría de ser independiente | RF-1 |
| Cividis, del repositorio de sus autores | La de Matplotlib: es otra versión, con hasta 23/255 de diferencia en un canal | RF-1 |
| Los textos de las licencias en `LICENSE-PALETTES.txt`, en la raíz: setuptools lo instala con el paquete | Solo en `THIRD_PARTY.md`, que no se instala: Apache-2.0, BSD y MIT piden que el texto acompañe a la copia | RF-2 |
| Con un tamaño, el máximo sube hasta completar la última banda y `intervals` pasa a ser el número que sale | Última banda más estrecha: los programas pintan bandas iguales entre el mínimo y el máximo (la tabla de colores de la vista 3D y la leyenda), y sus límites no serían los del dibujo | RF-3, RF-5, RF-17 |
| | Repartir el rango en bandas iguales algo menores: el tamaño dibujado no sería el pedido | RF-5 |
| Un solo campo, `interval_size`; 0 es «por número» | Otro campo que diga el modo: podrían contradecirse | RF-3, RF-7 |
| El recálculo, al construir los ajustes, al leerlos y al ajustar el rango; y un método para quien ponga los límites a mano | Recalcular en cada asignación: OGR InfraBlock convierte los límites a otra unidad después de ajustar, y el tamaño ya no estaría en ella | RF-6 |
| Al construir, no en el gradiente continuo | Siempre: OGR FEM2D lo dibuja con una copia de 256 intervalos, que se perdería | RF-6, RF-17 |
| Más de 256 bandas: el menor múltiplo del tamaño que quepa | Rechazarlo: con rango automático el número crece con los resultados, sin que nadie teclee nada | RF-8 |
| Tres campos planos para la tabla, que se conservan aunque se elija otra paleta | Un objeto anidado: más que comprobar para quien lo guarda | RF-10, RF-15 |
| La tabla en el mismo diálogo, en una segunda columna, deshabilitada si no se usa | Otro diálogo encima: no se vería la vista previa. Debajo: no cabría en 728 px de alto | RF-12 |

## Módulos

- `ogr_ui/palette_tables.py` (nuevo): las cinco tablas.
- `ogr_ui/contours.py`: `CUSTOM_PALETTE`, `MAX_BANDS`, `sample_colours`, los campos nuevos y `apply_interval_size`.
- `ogr_ui/dialogs/colour_table_editor.py` (nuevo): la edición de la tabla.
- `ogr_ui/dialogs/contour_options_dialog.py` y `ogr_ui/i18n/es.py`.

## Compatibilidad

Compatible: 0.2.11. Los campos nuevos tienen un valor por defecto que deja todo como estaba. La etiqueta con el tamaño del
intervalo del diálogo (`lbl_step`) pasa a ser una casilla (`sp_size`); ningún programa la usaba.

## Estrategia de tests

- Las tablas, contra los archivos publicados, copiados en `tests/data/palettes/`.
- El número de bandas, contra la cuenta a mano, con divisiones exactas que la coma flotante no hace exactas.
- Lo anterior a la 0.2.11: colores, límites y rótulos calculados con la `v0.2.10` y guardados en `tests/data`.
- La leyenda, por los píxeles de la imagen que pinta.
- Cada control del diálogo cambia lo que devuelve.

## Riesgos

- Un programa que compare entero lo que devuelve `to_dict`: lo dicen sus suites.
