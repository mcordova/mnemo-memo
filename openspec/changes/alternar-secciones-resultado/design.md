## Context

La página web (`static/index.html`) muestra siempre dos secciones dentro de
`#results`: `#capicua` (análisis de capicúa, renderizado por `renderCapicua`)
y la sección de palabras (`#status` + `#cards`, renderizada por
`renderMatches`). Ambas se dibujan en cada `search()`. Ver proposal.md - Why.

## Goals / Non-Goals

**Goals:**
- Dos casillas de verificación que controlen la visibilidad de cada sección.
- Orden estable: números arriba, palabras debajo cuando ambas están marcadas.
- Aplicar la selección al re-renderizar cada búsqueda.

**Non-Goals:**
- No cambiar el contenido ni la lógica del análisis capicúa ni de la búsqueda
  de palabras (solo su visibilidad).
- No persistir la selección entre recargas de página (se mantiene durante la
  sesión en variables del frontend).

## Decisions

- **Estado en variables de módulo con re-render en `search()`.**
  `renderCapicua` y `renderMatches` reciben un booleano `visible`; `search()`
  lee las casillas en cada llamada. Al cambiar una casilla, se dispara `search()`
  para aplicar la selección inmediatamente. Alternativa descartada: mantener el
  estado solo en los atributos `checked` y consultarlo al renderizar — igual de
  válida, pero leerlo explícitamente en `search()` evita acoplar el DOM con el
  estado.
- **Sección de palabras = `#status` + `#cards`.**
  Ocultar la sección completa cuando la casilla «Palabras» esté desmarcada,
  incluido el mensaje de estado y el aviso de «sin letras».
- **Controles dentro de `#results`.**
  Las casillas viven junto al panel de resultados y se muestran al hacer una
  búsqueda, sin añadir ruido al formulario de entrada.

## Risks / Trade-offs

- [Si ambas casillas están desmarcadas, el panel de resultados queda vacío y puede confundir] → `#results` se muestra igual (con los controles) para que el usuario pueda re-activar las secciones; no se oculta del todo.
