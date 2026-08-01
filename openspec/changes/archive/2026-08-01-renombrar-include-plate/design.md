## Context

El endpoint `GET /api/v1/plates/{plate}` en `app/main.py` declara
`include: bool = Query(default=False)`, pero la documentación de
`spec/openapi.yaml` anuncia `?include=mnemonic`. FastAPI valida el parámetro
booleano y responde `422` ante el valor literal `mnemonic`. Los consumidores
actuales son: `static/app.js` (usa `include=mnemonic`), `cli/mnemo.py` (usa
`include=true`) y `tests/test_api.py`. Ver proposal.md - Why.

## Goals / Non-Goals

**Goals:**
- Renombrar el parámetro a `include_mnemonic` con semántica explícita.
- Mantener el tipo booleano (`true`/`false`) y rechazar valores inválidos con `422`.
- Alinear implementación, documentación OpenAPI y consumidores.

**Non-Goals:**
- No cambiar el resto del contrato del endpoint (forma de la respuesta,
  normalización de letras, parámetro `limit`).
- No mantener compatibilidad con el nombre antiguo `include`.

## Decisions

- **Renombrar `include` → `include_mnemonic`, manteniendo `bool` como tipo.**
  El tipo booleano ya está validado por FastAPI y por el validador OpenAPI;
  el único defecto era la documentación que anunciaba un valor no booleano.
  Alternativa descartada: aceptar la cadena literal `mnemonic` como valor del
  parámetro booleano — obligaría a un tipo `str`/enumerado, complicando el
  contrato y desviándose del uso `true`/`false` del resto de la API.
- **Actualizar `spec/openapi.yaml` como única fuente del contrato.**
  `make lint` valida el OpenAPI y `make test-spec` comprueba la conformidad
  de la API con él; el renombrado debe reflejarse en el nombre del parámetro,
  sus descripciones y ejemplos.
- **Actualizar consumidores en el mismo cambio (breaking).**
  `static/app.js`, `cli/mnemo.py` y `tests/test_api.py` pasan a usar
  `include_mnemonic=true`, evitando estados intermedios rotos.

## Risks / Trade-offs

- [Breaking de API: clientes externos con `include=true` dejarán de funcionar] → Cambio explícito y documentado como **BREAKING**; los consumidores internos se actualizan en el mismo cambio.
- [Desincronización entre `spec/openapi.yaml` y el delta openspec] → `make test-spec` y `make lint` validan el OpenAPI real; el delta de `plates-api` documenta el contrato de comportamiento.
