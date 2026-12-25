# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
The Spanish of the texts of this package, and nothing else.

Taken from OGR Slip2D's dictionary (``ogr_gui/i18n/__init__.py``,
v0.1.486) entry by entry, the same words: a text of the suite reads the
same in every program. Each program adds its own dictionary with
:func:`ogr_ui.i18n.add_translations`.
"""
from __future__ import annotations

ES: dict[str, str] = {
    'A relative point needs a first point: give it as x, y.':
        'Un punto relativo necesita un primer punto: escríbelo como x, y.',
    'A smooth gradient has no intervals: it always blends the colours.':
        'Un degradado continuo no tiene intervalos: siempre mezcla los colores.',
    'A table has {0} colours at least.':
        'Una tabla tiene {0} colores como mínimo.',
    'A table has {0} colours at most.':
        'Una tabla tiene {0} colores como máximo.',
    'Accessible':
        'Accesible',
    'Add':
        'Añadir',
    'Appearance':
        'Aspecto',
    'Automatic range from the results':
        'Rango automático a partir de los resultados',
    'Blue to red':
        'De azul a rojo',
    'Cancel':
        'Cancelar',
    'Cancelling...':
        'Cancelando...',
    'Capture tolerances':
        'Tolerancias de captura',
    'Choose colour...':
        'Elegir color...',
    'Choose the custom table in «Palette:» to use its colours.':
        'Elige la tabla propia en «Paleta:» para usar sus colores.',
    'Click to toggle %s':
        'Clic para alternar %s',
    'Colours:':
        'Colores:',
    'Commands':
        'Órdenes',
    'Computing...':
        'Calculando...',
    'Constraints':
        'Restricciones',
    'Contour Options':
        'Opciones de contorno',
    'Custom table':
        'Tabla propia',
    'Dark':
        'Oscuro',
    'DATA TIPS':
        'DATOS',
    'Data tips':
        'Datos al pasar el cursor',
    'Decimal places: {0} at most.':
        'Decimales: {0} como máximo.',
    'Decimal places:':
        'Decimales:',
    'Enter X,Y:':
        'Introducir X,Y:',
    'Extension:':
        'Extensión:',
    'Figures: {0} at most.':
        'Cifras: {0} como máximo.',
    'Filled':
        'Relleno',
    'Filled (with lines)':
        'Relleno con líneas',
    'Find a menu command by its name and run it.':
        'Busca una orden de los menús por su nombre y la ejecuta.',
    'Find Command...':
        'Buscar orden...',
    'Fit to results':
        'Ajustar a los resultados',
    'From the results':
        'Según resultados',
    'From the lowest value to the highest:':
        'Del valor menor al mayor:',
    'Greyscale':
        'Escala de grises',
    'GRID':
        'REJILLA',
    'Grid node:':
        'Nodo de rejilla:',
    'Grid snap (F9)':
        'Forzar a rejilla (F9)',
    'Grid spacing':
        'Espaciado de rejilla',
    'Horizontal:':
        'Horizontal:',
    'Hot to cold':
        'De cálido a frío',
    "Hovering over a material, support or load shows its properties. 'Minimum' shows only the identity, enough to tell two objects apart while drawing.":
        'Al pasar el cursor sobre un material, soporte o carga se muestran sus propiedades. «Mínimo» muestra solo la identidad, bastante para distinguir dos objetos mientras se dibuja.',
    'Interface':
        'Interfaz',
    'Interpolated':
        'Interpolados',
    'Interval size:':
        'Tamaño del intervalo:',
    'Intervals given by:':
        'Intervalos dados por:',
    'It comes out of the number of intervals.':
        'Sale del número de intervalos.',
    'It comes out of the size of the intervals.':
        'Sale del tamaño de los intervalos.',
    'Language':
        'Idioma',
    'Left on, the range follows the data as results change, from the smallest value to the largest.':
        'Activado, el rango sigue a los datos según cambian los resultados, del menor valor al mayor.',
    'Left on, the range follows the data as results change. The upper bound uses a percentile so a single extreme value cannot squash everything else into one band.':
        'Activado, el rango sigue a los datos según cambian los resultados. El límite superior usa un percentil para que un único valor extremo no aplaste todo lo demás en una sola banda.',
    'Light':
        'Claro',
    'Line:':
        'Línea:',
    'Lines':
        'Líneas',
    'Maximum':
        'Máximo',
    'Maximum:':
        'Máximo:',
    'Minimum':
        'Mínimo',
    'Minimum:':
        'Mínimo:',
    'Mode:':
        'Modo:',
    'Move down':
        'Bajar',
    'Move up':
        'Subir',
    'Name:':
        'Nombre:',
    'No command matches. Try fewer letters.':
        'Ninguna orden coincide. Prueba con menos letras.',
    'None':
        'Ninguno',
    'Not available now.':
        'No disponible ahora.',
    'Number format':
        'Formato numérico',
    'Number of intervals:':
        'Número de intervalos:',
    'Object snap (F3)':
        'Forzar a objeto (F3)',
    'Off':
        'Desactivado',
    'One colour per interval':
        'Uno por intervalo',
    'One interval; the scale ends at {0}.':
        'Un intervalo; la escala acaba en {0}.',
    'ORTHO':
        'ORTO',
    'Orthogonal (F8)':
        'Ortogonal (F8)',
    'Orthogonal locks the movement to an axis when the cursor is within this angle of horizontal or vertical.':
        'El modo ortogonal fija el movimiento a un eje cuando el cursor está dentro de este ángulo respecto a la horizontal o la vertical.',
    'Orthogonal window:':
        'Ventana ortogonal:',
    'OSNAP':
        'OSNAP',
    'Palette:':
        'Paleta:',
    'Preferences':
        'Preferencias',
    'Preview:':
        'Vista previa:',
    'Rainbow (24 bands)':
        'Arcoíris (24 bandas)',
    'Range':
        'Rango',
    'Remove':
        'Quitar',
    'Reverse colours':
        'Invertir colores',
    'Saving the results file...':
        'Guardando el archivo de resultados...',
    'Scalar field':
        'Campo escalar',
    'Scientific notation':
        'Notación científica',
    'Set the range from the values actually present, once.':
        'Fijar el rango a partir de los valores presentes, una sola vez.',
    'Show:':
        'Mostrar:',
    'Smooth gradient':
        'Degradado continuo',
    'SNAP':
        'SNAP',
    'Snap':
        'Snap',
    'Stability':
        'Estabilidad',
    'That size gives more than {0} intervals: they will measure {1}, up to {2}.':
        'Ese tamaño da más de {0} intervalos: medirán {1}, hasta {2}.',
    'Their number':
        'Su número',
    'Their number will follow the range of the results.':
        'Su número dependerá del rango de los resultados.',
    'Their size':
        'Su tamaño',
    'Theme':
        'Tema',
    'The decimal mark is the point: write 1.2, not 1,2.':
        'El separador decimal es el punto: escribe 1.2, no 1,2.',
    'The value goes from {0} to {1}.':
        'El valor va de {0} a {1}.',
    'Tolerances are in SCREEN PIXELS. The canvas converts them to model units, which is what keeps snapping equally easy at any zoom; a tolerance in metres would get harder to use the further you zoomed out.':
        'Las tolerancias van en PÍXELES DE PANTALLA. El lienzo las convierte a unidades del modelo, que es lo que mantiene el forzado igual de cómodo a cualquier zoom; una tolerancia en metros sería más difícil de usar cuanto más se alejara la vista.',
    'Type a point and press Enter: x, y or x y with a decimal point, @dx, dy from the last point, or @distance<angle in degrees.':
        'Escribe un punto y pulsa Intro: x, y o x y con punto decimal, @dx, dy desde el último punto, o @distancia<ángulo en grados.',
    'Type the name of a command':
        'Escribe el nombre de una orden',
    'Vertex:':
        'Vértice:',
    'Vertical:':
        'Vertical:',
    'Write a colour as #rrggbb, for example #1f77b4.':
        'Escribe un color como #rrggbb, por ejemplo #1f77b4.',
    'Write a point as x, y or x y with a decimal point (1.5, 2.5 or 1.5 2.5), @dx, dy or @distance<angle.':
        'Escribe un punto como x, y o x y con punto decimal (1.5, 2.5 o 1.5 2.5), @dx, dy o @distancia<ángulo.',
    'Write a polar point as @distance<angle, with the angle in degrees.':
        'Escribe un punto polar como @distancia<ángulo, con el ángulo en grados.',
    'X: 0.000   Y: 0.000':
        'X: 0.000   Y: 0.000',
    '{0} colours for {1} intervals: the last colour is repeated.':
        '{0} colores para {1} intervalos: se repite el último.',
    '{0} colours for {1} intervals: the last ones are not used.':
        '{0} colores para {1} intervalos: los últimos no se usan.',
    '{0} intervals; the scale ends at {1}.':
        '{0} intervalos; la escala acaba en {1}.',
}
