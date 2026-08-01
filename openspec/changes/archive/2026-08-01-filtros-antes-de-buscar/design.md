## Context

See proposal.md — Why. El frontend es HTML/CSS/JS plano en `static/`. Hoy
`search()` (static/app.js) es el único orquestador: desde él se invoca
`renderCapicua` y `renderMatches`, que ya ocultan su sección según la casilla
correspondiente. Los tres puntos de entrada a la búsqueda (botón, tecla Enter y
botones de ejemplo) ya convergen en `search()`.

## Goals / Non-Goals

- **Goal**: una única fuente de verdad para el candado «marca al menos una
  casilla», con el botón como espejo visual.
- **Goal**: ocultar los resultados existentes cuando ambas casillas quedan
  desmarcadas.
- **Non-Goal**: cambios en el backend, en la API o en la semántica de búsqueda
  cuando hay al menos una sección marcada.
- **Non-Goal**: nuevas dependencias.

## Decisions

1. **El candado vive en `search()`**. Como todos los caminos de búsqueda ya
   pasan por ahí, un early-return con el aviso cubre botón, Enter y ejemplos a
   la vez. El atributo `disabled` del botón solo es un espejo visual que se
   actualiza en los listeners de las casillas y al cargar la página.
   - Alternativa descartada: deshabilitar el disparador en cada sitio
     (duplica lógica y olvida los botones de ejemplo).
   - Alternativa descartada: interceptar solo Enter (deja fuera ejemplos).
2. **Ocultar resultados completos**. Al desmarcar la última casilla se oculta
   `#results` por completo (no solo cada sección), porque el candado impide
   nuevas búsquedas y el contenido visible quedaría desincronizado con la
   selección.
3. **Aviso corto persistente**. Un párrafo pequeño con `aria-live="polite"`
   bajo las casillas, visible únicamente mientras ambas estén desmarcadas. No
   es un modal ni un aviso temporal.

## Risks / Trade-offs

- [Botón `disabled` sin el candado en `search()` → Enter seguiría buscando] →
  la comprobación es en `search()`; `disabled` es decorativo.
- [Estado desincronizado: casillas desmarcadas pero resultados visibles] →
  desmarcar la última casilla oculta `#results`.

## Migration Plan

Sin plan de despliegue especial: cambio puro de frontend, se publica con el
siguiente despliegue. Rollback = revertir el commit.

## Open Questions

_(ninguna)_
