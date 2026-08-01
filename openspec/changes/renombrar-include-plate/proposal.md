## Why

`GET /api/v1/plates/{plate}` documenta el uso `?include=mnemonic`, pero el
parámetro está tipado como booleano y rechaza ese valor con `422`. El nombre
`include` es ambiguo (no indica qué se incluye) y el valor documentado no es
válido para el tipo.

## What Changes

- **BREAKING** Renombrar el parámetro de consulta `include` a `include_mnemonic`
  en `GET /api/v1/plates/{plate}`, con valor booleano `true`/`false` (por defecto
  `false`).
- Actualizar los consumidores del parámetro (frontend, CLI, tests) y la
  documentación de `spec/openapi.yaml` para usar `include_mnemonic=true`.

## Capabilities

### New Capabilities
- `plates-api`: contrato del endpoint de análisis de matrícula
  (`GET /api/v1/plates/{plate}`), incluyendo el parámetro `include_mnemonic`.

### Modified Capabilities
<!-- Ninguna: la capability capicua no cambia su comportamiento. -->

## Impact

- `app/main.py`: firma del endpoint `analyze_plate`.
- `spec/openapi.yaml`: definición del parámetro y descripciones.
- `cli/mnemo.py`: llamada a `include=true`.
- `static/app.js`: llamada a `include=mnemonic`.
- `tests/test_api.py`: caso de `include`.
