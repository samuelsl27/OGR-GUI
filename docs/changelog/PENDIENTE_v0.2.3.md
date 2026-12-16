# OGR GUI 0.2.3 — sin publicar

Un cambio compatible, la [spec 009](../../spec/features/009-columnas-que-caben/spec.md): **columnas
de tabla que se leen enteras**. Lo pidió OGR SupraBlock el 2026-12-16
(`Block/Promps/2026_12_16_suprablock_pide_ogr_gui_columnas_que_caben.md`, corrección R01-14 de su
revisión 01), con copia a OGR InfraBlock y a OGR-CoreBlock.

## 1. Qué cambia

Se completa en la T7.

## 2. Qué se encontró

Reproducido en `ogr_ui` el 2026-12-16, sin pantalla, con Segoe UI 9 y el tema claro, solo con Qt:

- una casilla numérica en una columna `ResizeToContents` cuyo rango, sufijo y valor cambian después
  de ponerla: la columna se queda en 67 px y su línea tiene 48 px para «-123456.75 kPa», que pide 79;
- una columna `Stretch` con «Factor of safety (critical)»: 89 px para 134;
- 19 columnas de «-422.44» con la cabecera «Force to Prevent Toppling (kN/m)»: 3 895 px para 874 de
  números;
- dos columnas cortas con la última estirada en 573 px: la segunda se queda con 522.

## 3. Qué tiene que cambiar cada programa

Se completa en la T7.
