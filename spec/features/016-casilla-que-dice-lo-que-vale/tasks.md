# Tareas 016 — La casilla numérica dice por qué rechaza, y lo que muestra es lo que vale

En orden de dependencia, tests primero; se marca `[x]` con la suite entera en verde.

- [x] **T1** La coma se dice — RF-1, RF-15
  - Hecho cuando: `TestTheComma` está en verde.
- [x] **T2** Rango, decimales e Intro — RF-2, RF-3, RF-4, RF-8, RF-9
  - Hecho cuando: `TestWhatIsShownIsWhatIsUsed` y `TestEnter` están en verde.
- [x] **T3** La científica — RF-5, RF-6, RF-7
  - Hecho cuando: `TestScientific` está en verde.
- [x] **T4** La exacta — RF-13
  - Hecho cuando: `TestThePreciseBox` está en verde.
- [x] **T5** Conservar el valor, y los dos diálogos — RF-12, RF-14
  - Hecho cuando: `tests/test_keep_values_v028.py` está en verde.
- [x] **T6** Las celdas — RF-11
  - Hecho cuando: `TestTheCells` está en verde.
- [x] **T7** El número suelto y el censo — RF-10, RF-16
  - Hecho cuando: `TestAskingForANumber` está en verde.
- [x] **T8** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en la tabla «Validación» de la spec; los tests nuevos se han visto fallar en la
    0.2.7; la lista de diseño está marcada; el changelog, `consumidores.md`, `roadmap.md`, `AGENTS.md` y D-7 están al
    día; las suites de los programas han corrido contra este árbol.
