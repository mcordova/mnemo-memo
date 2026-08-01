## Why

Hoy las casillas para elegir qué secciones ver (Números capicúa / Palabras)
viven dentro del área de resultados: se deciden después de buscar. Además, con
ambas desmarcadas la búsqueda se ejecuta y simplemente no muestra nada, lo cual
confunde. Se propone moverlas al formulario, antes de buscar, y convertir la
selección en un requisito: sin al menos una casilla marcada no se puede
consultar.

## What Changes

- Mover las casillas «Números (capicúa)» y «Palabras» desde `#results` a la
  tarjeta del formulario, debajo del input de la matrícula. El botón «Buscar»
  queda a la derecha del bloque formado por el input y las casillas.
- Si ambas casillas están desmarcadas: el botón «Buscar» se deshabilita y se
  muestra un texto corto indicando que hay que marcar al menos una opción.
- El candado se aplica a todos los caminos de búsqueda: botón, tecla Enter y
  botones de ejemplo.
- Al desmarcar ambas casillas tras una búsqueda ya realizada, el resultado que
  esté en pantalla se oculta.
- La selección se sigue aplicando a cada búsqueda: una sola sección visible, o
  ambas (números arriba, palabras debajo).

## Capabilities

### New Capabilities

_(ninguna)_

### Modified Capabilities

- `result-display`: cambia la ubicación de las casillas (área de resultados →
  formulario, antes de buscar) y convierte la selección en requisito previo de
  la búsqueda (botón deshabilitado + aviso + candado en Enter/ejemplos + se
  ocultan los resultados existentes si ambas quedan desmarcadas).

## Impact

- `static/index.html`: mover el bloque `.filtros` dentro de `.panel`, debajo del
  input de la matrícula.
- `static/app.js`: candado en `search()` (early return + aviso), estado
  `disabled` del botón reflejando la selección, ocultar resultados al desmarcar
  ambas casillas y listeners de las casillas en el formulario.
- `static/style.css`: layout del `.panel` (columna con input + casillas y el
  botón a la derecha) y estilo del aviso corto.
- Tests: actualizar las pruebas/smoke del frontend para el nuevo
  comportamiento; `make lint` y `make test` en verde.
