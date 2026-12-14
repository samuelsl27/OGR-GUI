# OGR GUI 0.2.2 — sin publicar

Un cambio compatible, la [spec 008](../../spec/features/008-rotulo-que-no-ensancha/spec.md): **un
rótulo de la barra que no ensancha la ventana**. Lo avisó OGR SupraBlock el 2026-12-14
(`Block/Promps/2026_12_14_suprablock_avisa_ogr_gui_y_coreblock_barra_que_ensancha_y_procesos_huerfanos.md`,
defecto R01-36 de su revisión 01); lo necesita también OGR InfraBlock.

## 1. Qué cambia

Se completa en la T6.

## 2. Qué se encontró

- **Un rótulo permanente de la barra de estado pide su texto entero como ancho mínimo, y la ventana
  lo hereda.** `ElidingStatusBar` corta su mensaje temporal, pero no lo que se le añade con
  `addPermanentWidget`. En SupraBlock la barra juntaba los avisos del vuelco, uno por muestra de un
  probabilista: con 10 000 muestras la ventana pedía 2 247 240 px, Windows no pudo crear la
  superficie (`CreateDIBSection failed`) y el proceso abortó (0xC0000409), perdiendo el trabajo.
  Con cinco juntas, sin probabilista, ya pedía 3 084 px.
- **Reproducido aquí** (2026-12-14, sin pantalla): una ventana con `ElidingStatusBar` y un `QLabel`
  permanente pide 230 px de ancho mínimo con 10 caracteres, 12 062 px con 1 000 y 1 200 158 px con
  100 000.
- **Fijar solo el mínimo no basta.** Con el mínimo del rótulo fijo, como hace SupraBlock, el mínimo
  de la ventana se queda en 66 px, pero su tamaño preferido sigue en 524 311 px con 10 000 avisos:
  una ventana que se ajusta a su contenido (`adjustSize()`) crece igual. Por eso el rótulo limita
  también su ancho preferido (RF-3).

## 3. Qué tiene que cambiar cada programa

Se completa en la T6.
