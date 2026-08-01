## Why

En la página web, cada búsqueda muestra siempre las dos secciones de resultados
(análisis capicúa y lista de palabras), sin posibilidad de elegir cuál se ve.
Algunas búsquedas solo necesitan el número capicúa o solo las palabras.

## What Changes

- Añadir en la interfaz web dos casillas de verificación para controlar la
  visibilidad de cada sección de resultados: «Números (capicúa)» y «Palabras».
- Con ambas activadas, las secciones se muestran en orden: primero los números
  (análisis capicúa) y debajo las palabras (lista de mnemónicos).
- Con una sola activada, se muestra únicamente esa sección; con ninguna, no se
  muestran resultados.
- La configuración de las casillas persiste al re-hacer una búsqueda.

## Capabilities

### New Capabilities
- `result-display`: visibilidad de las secciones de resultados en la web
  (números/capicúa y palabras), con casillas para mostrar una, la otra o ambas.

### Modified Capabilities
<!-- Ninguna: la capability capicua no cambia su comportamiento. -->

## Impact

- `static/index.html`: controles con las casillas de verificación.
- `static/app.js`: lógica de visibilidad en `renderCapicua` y `renderMatches`.
- `static/style.css`: estilo del bloque de casillas.
