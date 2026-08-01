## Context

Ver `proposal.md` — Why. El proyecto es spec-driven: el contrato API vive en
`spec/openapi.yaml` y la app está en FastAPI + SQLite, frontend vanilla (sin
frameworks ni build step) y CLI Python con modo HTTP y `--offline`. Las reglas
(`AGENT_RULES.md`) exigen que cualquier cambio de comportamiento de la API se
declare primero en el spec y se valide con `make lint` / `make test-spec`.

El análisis de capicúa es una funcionalidad puramente derivable de la entrada
(la parte numérica de la matrícula): no requiere datos del diccionario ni del
índice SQLite. La búsqueda mnemotécnica (el contrato API existente) no cambia.

## Goals / Non-Goals

**Goals:**

- Implementar el análisis de capicúa en el cliente (frontend y CLI), sin tocar
  el contrato API ni `app/main.py`.
- Lógica compartida entre CLI (Python) y frontend (JS) con una única tabla de
  casos de prueba definida por el spec.
- Resaltado con color e icono de celebración solo cuando es capicúa; vecinos
  más cercanos y diferencias cuando no.

**Non-Goals:**

- No exponer el análisis vía API ni modificar `spec/openapi.yaml`.
- No cambiar la búsqueda mnemotécnica ni la validación de matrículas.
- No añadir dependencias ni build step al frontend.

## Decisions

**1. El análisis vive en el cliente, no en la API.**

La parte numérica se extrae de la misma entrada que ya maneja el frontend y el
CLI. No necesita datos servidos por la API y hacerlo en el cliente da respuesta
inmediata sin round-trip.

- *Alternativa descartada*: endpoint nuevo `GET /api/v1/plates/{plate}/capicua`
  o campo extra en la respuesta. Añadiría superficie de contrato, churn de spec
  y conformidad, para una función pura sin valor servidor. Se revisaría si algún
  día otro cliente necesitara el análisis.

**2. Módulo puro compartido en Python + espejo en JS.**

- `app/capicua.py`: funciones puras sin dependencias — `extraer_digitos(texto)`,
  `es_capicua(n)`, `vecino_inferior(n)`, `vecino_superior(n)`. El CLI
  (`cli/mnemo.py`) las importa.
- `static/capicua.js`: mismo algoritmo en JS, isomórfico con el de Python,
  cargado antes de `app.js`. El frontend lo usa para pintar el panel.
- La única fuente de verdad del comportamiento son los escenarios de
  `specs/capicua/spec.md`; la tabla de casos se usa como matriz de pruebas en
  Python (`tests/test_capicua.py`) y como referencia cruzada en los tests JS
  (smoke con Node si está disponible; en pytest no aplica).
- *Alternativa descartada*: una sola implementación servida por la API — volver
  al punto 1. *Alternativa descartada*: duplicar sin test compartido — se
  corrompe la sincronización.

**3. Cálculo de vecinos por construcción, no por escaneo.**

Para cada dirección se construye el capicúa reflejando la mitad izquierda y
ajustando el dígito central si el resultado queda del lado equivocado. Es
O(longitud del número) y robusto ante entradas largas.

- *Alternativa descartada*: decrementar/incrementar hasta encontrar capicúa —
  simple pero O(diferencia), inaceptable para números grandes (p. ej. `9…`).

**4. Color en el CLI condicionado al terminal.**

Se emiten códigos ANSI solo cuando `stdout.isatty()`; si la salida está
redirigida o es una tubería, se muestra texto plano (requisito del spec).

**5. Resaltado en el frontend con CSS + emoji.**

Reutiliza `static/style.css`: clase de resaltado para el número capicúa (color
de fondo/acento) e icono de celebración `🎉` junto al número. Sin librerías.

## Risks / Trade-offs

- **Doble implementación (Python/JS) puede divergir** → la matriz de escenarios
  del spec es idéntica en ambos lados y se menciona la correspondencia en los
  tests; el smoke de JS se ejecuta si hay Node disponible.
- **Números extremadamente largos** → el algoritmo constructivo es O(dígitos);
  se valida el análisis de ceros iniciales y números de un dígito en los tests.
- **Emoji/color puede no renderizar en terminales básicos** → el color se
  degrada a texto plano (punto 4) y el icono solo aparece en el frontend.

## Migration Plan

Sin migración de datos ni de contrato: es una adición en el cliente. El
despliegue es el habitual del proyecto (servir `static/` + CLI). Rollback:
eliminar el bloque de análisis del frontend y la llamada en el CLI; no afecta a
la API ni a la base de datos.
