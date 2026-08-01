## 1. Endpoint

- [x] 1.1 Renombrar en `app/main.py` el parámetro `include` a `include_mnemonic` en `analyze_plate` (`include_mnemonic: bool = Query(default=False)`) y ajustar la condición `if include:`
- [x] 1.2 Comprobar que `?include_mnemonic=true` devuelve `200` con mnemónico y `?include_mnemonic=false`/ausente lo omite; `include_mnemonic=mnemonic` responde `422`

## 2. OpenAPI

- [x] 2.1 Actualizar `spec/openapi.yaml`: nombre del parámetro `include_mnemonic` (tipo boolean), descripciones y ejemplos que mencionaban `include=mnemonic`

## 3. Consumidores

- [x] 3.1 Actualizar `static/app.js` para llamar `?include_mnemonic=true`
- [x] 3.2 Actualizar `cli/mnemo.py` para llamar `?include_mnemonic=true`
- [x] 3.3 Actualizar `tests/test_api.py` para usar `include_mnemonic=true`

## 4. Verificación

- [x] 4.1 `make lint` (validación OpenAPI) en verde
- [x] 4.2 `make test` y `make test-spec` en verde
- [x] 4.3 Comprobación manual: `GET /api/v1/plates/1234%20bcd?include_mnemonic=true` responde `200` con mnemónico
