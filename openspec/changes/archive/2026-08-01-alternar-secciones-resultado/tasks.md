## 1. Controles

- [x] 1.1 Añadir en `static/index.html` un bloque de casillas en `#results` con «Números (capicúa)» y «Palabras», ambas marcadas por defecto
- [x] 1.2 Añadir en `static/style.css` el estilo del bloque de casillas (`filtros`)

## 2. Lógica

- [x] 2.1 En `static/app.js`, referenciar las casillas y pasar un booleano de visibilidad a `renderCapicua` y `renderMatches`
- [x] 2.2 Hacer que `renderCapicua` oculte el panel cuando su casilla esté desmarcada, y `renderMatches` oculte `#status` + `#cards` cuando la suya esté desmarcada
- [x] 2.3 Al cambiar una casilla, re-ejecutar `search()` para aplicar la selección

## 3. Verificación

- [x] 3.1 Smoke manual con `make serve`: buscar `1234 BCD` con ambas casillas (números arriba, palabras debajo), con una sola y con ninguna
- [x] 3.2 `make lint` y `make test` en verde (sin regresión)
