## 1. HTML

- [x] 1.1 Mover el bloque `.filtros` (casillas «Números (capicúa)» y «Palabras») desde `#results` a `.panel`, debajo del input de la matrícula
- [x] 1.2 Añadir un párrafo corto de aviso (`aria-live="polite"`, oculto por defecto) bajo las casillas indicando que hay que marcar al menos una opción
- [x] 1.3 Dejar el botón «Buscar» a la derecha del bloque formado por input + casillas (sin alterar su id `go`)

## 2. CSS

- [x] 2.1 Ajustar el layout de `.panel` para la nueva disposición (columna input + casillas, botón a la derecha) y adaptar `.filtros`
- [x] 2.2 Estilizar el aviso corto (texto pequeño, color discreto) con su clase propia

## 3. Lógica (app.js)

- [x] 3.1 Añadir `updateSearchGate()`: deshabilitar `go` cuando ninguna casilla esté marcada y mostrar/ocultar el aviso en consecuencia; invocarlo al cargar y en cada `change` de casilla
- [x] 3.2 En `search()`: early return (sin búsqueda) cuando ninguna casilla esté marcada, y ocultar `#results` en ese caso
- [x] 3.3 Mantener el filtrado por sección en `renderCapicua`/`renderMatches` (una sola sección visible, o ambas: números arriba, palabras debajo)

## 4. Verificación

- [x] 4.1 Smoke manual con `make serve`: casillas visibles en el formulario antes de buscar; con ambas desmarcadas el botón queda deshabilitado, se muestra el aviso y Enter no busca; al desmarcar ambas tras una búsqueda los resultados se ocultan; con una sola casilla funciona como antes
- [x] 4.2 Actualizar/añadir el smoke de frontend (harness Node) para los nuevos escenarios
- [x] 4.3 `make lint` y `make test` en verde (sin regresión)
