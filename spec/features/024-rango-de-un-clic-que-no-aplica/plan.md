# Plan 024 — Un rango de un clic que no aplica se deshabilita con su motivo

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| El rango lleva, por clave de campo, el motivo por el que no vale (`RangePreset.not_for`) | Que el campo diga qué rangos no admite: un rango se identifica por su etiqueta, que es un texto traducible | RF-1 |
| Un motivo vacío se rechaza al declarar el rango | Al abrir el diálogo: el error saldría lejos de donde está | RF-2 |
| Una clave que no es de ningún campo del diálogo no es un error | Rechazarla: el mismo rango sirve a diálogos con campos distintos, y el rango no los conoce | RF-1 |
| El motivo como texto enriquecido, igual que el de los modos | Texto plano: Qt no parte sus líneas | RF-3, RF-4 |

## Módulos

- `ogr_ui/contours.py` — el argumento nuevo de `RangePreset`.
- `ogr_ui/dialogs/contour_options_dialog.py` — los botones, al abrir y al cambiar de campo.

## Compatibilidad

Compatible. El argumento nuevo va el último y por defecto no cambia nada.

## Estrategia de tests

`tests/test_range_gate_v0213.py`: lo que hace un botón se mira en lo que devuelve el diálogo al aceptar.

## Riesgos

Ninguno conocido.
