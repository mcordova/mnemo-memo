# 01 — analyze-plate

> Spec-driven: este documento es la entrada; el siguiente paso será reflejarlo
> en `spec/openapi.yaml` y luego implementarlo conforme a `AGENT_RULES.md`.

## Contexto y problema

Hoy la búsqueda solo recibe **letras** (`/api/v1/mnemo/BCD`). El usuario que
quiere memorizar su matrícula teclea la matrícula completa (`1234 BCD`), no las
letras sueltas.

Estado actual:

- **CLI HTTP**: pasa `1234 BCD` tal cual → 422 por el spec (`1-8 letras`).
- **CLI offline**: sí extrae letras, pero esa lógica no está en la API.
- **API**: no existe ninguna ruta de análisis de matrículas.

La feature **analyze-plate** expone la extracción de letras vía API para que
frontend y CLI (ambos modos) acepten matrículas completas.

## Objetivo

Dada cualquier combinación de letras y números en texto libre (`1234 BCD`,
`M-1234-BC`, `1234BCD`, minúsculas, con guiones/espacios…), la API debe:

1. Normalizarla (mayúsculas, quitar no-alfabéticos).
2. Extraer **todas** las letras (`A-Z` y `Ñ`).
3. Devolver las letras listas para la búsqueda mnemotécnica.

## Decisiones (validadas con el usuario)

1. **Sin validación de matrícula completa**: fase 1 = extraer letras de
   cualquier combinación letras+números. No se verifica formato ni si es una
   matrícula española real. Quedan **fuera de alcance**: detección de formato,
   prefijos provinciales y matrículas excepcionales (históricas, policía,
   militares, gobierno, cuerpo diplomático).
2. **Se mantiene la ruta `/api/v1/mnemo/{letters}`** tal cual.
3. **La ruta nueva acepta `?include=mnemonic`**: por defecto devuelve solo el
   análisis; con el flag incluye también las palabras mnemotécnicas en la misma
   respuesta (misma forma que `/mnemo`), para que el frontend pueda hacer una
   sola llamada si lo desea.

## Regla de extracción

1. Normalizar: `upper()`, conservar solo caracteres alfabéticos (`A-Z`, `Ñ`).
2. Validar: sin letras → error; más de 8 letras → error; carácter fuera de
   `A-ZÑ` → error.
3. Las letras extraídas se usan tal cual como objetivo mnemotécnico.

## Casos límite

| Entrada | Letras extraídas | Resultado |
| --- | --- | --- |
| `1234 BCD` | `BCD` | ok |
| `1234BCD` | `BCD` | ok |
| `m-1234-bc` | `MBC` | ok (todas las letras) |
| `12B34CD` | `BCD` | ok |
| `BC D` | `BCD` | ok (espacios ignorados) |
| `ñ` | `Ñ` | ok |
| `MBC` (solo letras) | `MBC` | ok |
| `1234` (sin letras) | — | error 422 |
| `` (vacío) | — | error 422 |
| `1234 BCDEFGHI` (9 letras) | — | error 422 (>8) |
| `1234 ÁBC` (`Á` no admitida) | — | error 422 |

## Criterios de aceptación

- [ ] Nueva ruta `GET /api/v1/plates/{plate}` que cumple la tabla de casos límite.
- [ ] `?include=mnemonic` devuelve el bloque `mnemonic` con la misma forma que
      `/api/v1/mnemo/{letters}` (`mode`, `count`, `matches`); sin el flag no aparece.
- [ ] `/api/v1/mnemo/{letters}` se mantiene intacta (sin breaking change).
- [ ] El CLI en **modo HTTP** acepta matrículas completas (`mnemo.py "1234 BCD"`),
      igual que el offline.
- [ ] La página de inicio acepta matrículas completas además de letras sueltas.
- [ ] `make lint` (spec válido) y `make test-spec` (conformance) en verde.
- [ ] `make test` completo en verde (tests nuevos incluidos).

## Contrato API propuesto

`GET /api/v1/plates/{plate}` → 200 | 422

```json
// sin flag
{ "plate": "1234 BCD", "letters": "BCD" }

// con ?include=mnemonic
{
  "plate": "1234 BCD",
  "letters": "BCD",
  "mnemonic": { "mode": "exact", "count": 10, "matches": [ { "word": "becado", "syllables": ["be","ca","do"], "initials": "BCD" } ] }
}
```
