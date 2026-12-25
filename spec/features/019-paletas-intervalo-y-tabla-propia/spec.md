# Spec 019 — Más paletas, el intervalo por su tamaño y una tabla de colores propia

> Estado: implementada en la rama `dev/019-paletas-intervalo-y-tabla-propia`; pendiente del visto bueno de la propietaria

## Contexto y objetivo

Lo pide OGR SupraBlock (su R02-28, 2026-12-24) para el diálogo «Contour Options...», que usan todos los programas. Hoy hay
siete paletas; el ingeniero solo puede dar el número de intervalos, y no puede usar los colores de su empresa ni los de otro
informe. Quien lee tensiones quiere bandas de 50 kPa, no ocho bandas de 43.75.

## Usuarios / actores

- El ingeniero que dibuja contornos en OGR SupraBlock, OGR InfraBlock u OGR FEM2D.
- Los programas, que guardan los ajustes y dibujan con ellos.

## Historias de usuario

- H1: Como ingeniero quiero una paleta de uso común en publicaciones, legible en gris y con daltonismo.
- H2: Como ingeniero quiero decir cuánto mide cada banda, para que sus límites sean números redondos.
- H3: Como ingeniero quiero mis propios colores, con nombre, y que se guarden con el proyecto.

## Requisitos funcionales (EARS)

Paletas:

- **RF-1**: EL SISTEMA ofrecerá las paletas Turbo, Magma, Plasma, Cividis y Batlow con los 256 colores que publican sus autores.
- **RF-2**: EL SISTEMA llevará la fuente y la licencia de cada tabla en el repositorio y en el paquete instalado.

Intervalo por su tamaño:

- **RF-3**: DONDE se dé un tamaño de intervalo, EL SISTEMA dibujará (máximo − mínimo) / tamaño bandas, redondeado hacia arriba.
- **RF-4**: SI la división es exacta salvo el error de coma flotante, ENTONCES EL SISTEMA no añadirá una banda.
- **RF-5**: DONDE se dé un tamaño y la división no sea exacta, EL SISTEMA dará a la última banda el mismo tamaño que a las
  demás y subirá el máximo hasta su final.
- **RF-6**: CUANDO el rango se ajuste a los resultados, EL SISTEMA recalculará el número de bandas con el tamaño dado.
- **RF-7**: SI el tamaño no es un número finito mayor que cero, ENTONCES EL SISTEMA usará el número de intervalos.
- **RF-8**: SI el tamaño da más de 256 bandas, ENTONCES EL SISTEMA usará el menor múltiplo entero del tamaño que dé 256 o menos.
- **RF-9**: EL SISTEMA dirá en el diálogo cuántos intervalos salen, de qué tamaño y dónde acaba la escala, o que dependerán de
  los resultados si el rango es automático y no los tiene.

Tabla propia:

- **RF-10**: DONDE se elija la tabla propia, EL SISTEMA dibujará con sus colores, del valor menor al mayor, interpolados o uno
  por banda, según se elija.
- **RF-11**: DONDE la tabla dé un color por banda y falten colores, EL SISTEMA dará el último a las bandas que faltan y lo dirá
  en el diálogo; los que sobren no se usan.
- **RF-12**: EL SISTEMA permitirá en el diálogo poner nombre a la tabla y añadir, quitar, ordenar y cambiar sus colores, con el
  selector de color y escribiendo `#rrggbb`.
- **RF-13**: CUANDO se elija la tabla propia por primera vez, EL SISTEMA la empezará con los colores de la paleta que había.
- **RF-14**: SI la tabla guardada no tiene colores válidos, ENTONCES EL SISTEMA dibujará con la paleta por defecto.

Todo:

- **RF-15**: EL SISTEMA guardará lo nuevo con los ajustes de contorno, en valores simples de JSON, y lo recuperará igual.
- **RF-16**: EL SISTEMA leerá lo guardado hasta la 0.2.10 y lo dibujará igual; ningún valor por defecto cambia.
- **RF-17**: EL SISTEMA pintará la leyenda con los mismos colores y límites que el dibujo en todos los casos anteriores.

## Requisitos no funcionales

Linux, Windows y macOS; inglés y español; los dos temas. El motor de contornos, sin Qt. Ninguna dependencia nueva.

## Diseño

- **D-4**: lo que no aplica (el número con un tamaño, la tabla con otra paleta) se ve deshabilitado, con su porqué.
- **D-7**: el diálogo dice dónde acaba la escala; un color mal escrito no entra, y se dice.
- **D-10**: el diálogo cabe en 1366×728 en español; Magma, Plasma, Cividis y Batlow crecen en luminosidad.
- **D-12**: la leyenda sale de la misma función que el dibujo.

## Qué cambia para los programas

Compatible, tercer número: **0.2.11**. Los ajustes guardados llevan cuatro campos más. Un programa que ponga los límites a mano
en unos ajustes con tamaño tiene que pedir el recálculo; hoy, OGR FEM2D (changelog, §4).

## Casos límite

- Tamaño mayor que el rango: una banda.
- Rango vacío o invertido, con un tamaño: una banda desde el mínimo.
- Gradiente continuo: no hay bandas. El tamaño fija las marcas de la leyenda y los colores se interpolan siempre.
- Invertir los colores invierte también la tabla propia.
- Un programa con una versión anterior lee los ajustes nuevos: ignora los campos y dibuja la tabla propia con la paleta por
  defecto.

## Fuera de alcance

- Guardar tablas propias para otros proyectos, importarlas o exportarlas.
- Colores en posiciones desiguales, o límites de banda uno a uno.
- Cambiar los seis puntos de color de «Viridis» por su tabla entera: cambiaría lo ya dibujado.

## Criterios de finalización

- Todos los RF con su test y la suite entera en verde en las tres plataformas.
- Las suites de OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock contra este árbol, y los tests de contornos de OGR FEM2D, que
  no va a fijar esta versión todavía.
- La lista de diseño marcada y las capturas miradas.

## Dudas abiertas

Ninguna. Decisiones que confirma la propietaria con su visto bueno: RF-5 (el máximo sube), RF-8 (256 bandas) y RF-11.
