# Reglas para agentes de IA — mnemo-memo

Este proyecto se desarrolla con **Spec-Driven Development**: el contrato API es
la fuente de verdad y todo el resto (backend, tests, CLI, frontend) se ajusta a
él. Estas reglas son obligatorias para cualquier agente que toque el código.

## Flujo obligatorio al tocar la API

1. **Primero el spec**: edita `spec/openapi.yaml` con el cambio deseado.
2. **Valida el spec**: `make lint` (`openapi_spec_validator`).
3. **Implementa** en `app/main.py` (y `app/db.py`/`app/syllabifier.py` si hace
   falta) exactamente lo que el spec declara.
4. **Verifica conformidad**: `make test-spec` (schemathesis contra la app viva).
5. **Ejecuta la suite completa**: `make test` (nunca dejar algo en rojo).

Nunca cambies el comportamiento de la API sin actualizar primero el spec.
Nunca añadas endpoints, campos o códigos de estado que no estén en el spec.

## Comandos de verificación

| Comando | Qué hace |
| --- | --- |
| `make lint` | Valida `spec/openapi.yaml` |
| `make test` | pytest completo (unit + API + conformance) |
| `make test-spec` | Solo conformance schemathesis |
| `make db` | (Re)construye `app/data/mnemo.db` desde el wordlist |
| `make serve` | Servidor en `http://127.0.0.1:$(MNEMO_PORT)` (8778 por defecto) |

Ejecuta siempre los tests tras cualquier cambio de código. Si añades
funcionalidad nueva, añade tests.

## Conformidad schemathesis

- `tests/test_spec.py` somete la app a schemathesis usando el spec como
  referencia. Es obligatorio que pase.
- Dos checks están **desactivados a propósito** (no volver a activarlos sin
  justificarlo en comentario): `negative_data_rejection` (FastAPI acepta query
  params desconocidos) y `positive_data_acceptance` (las reglas de negocio
  rechazan datos sintácticamente válidos).
- `POST /api/v1/admin/rebuild` queda excluida del fuzzing: es una operación
  pesada.

## Estructura y convenciones

- `spec/openapi.yaml` — contrato (fuente de verdad), se valida con `make lint`.
- `app/syllabifier.py` — silabeador RAE, Python puro, sin dependencias.
- `app/db.py` — capa de acceso a SQLite (SQL plano, sin ORM).
- `app/main.py` — FastAPI; únicamente lo que declara el spec; sirve `static/`.
- `static/` — frontend vanilla (HTML/CSS/JS), **sin frameworks ni build step**.
  Añadir una librería JS requiere justificación.
- `cli/mnemo.py` — consola; modo HTTP por defecto y `--offline` (SQLite directo).
- `tests/` — `test_syllabifier.py`, `test_api.py`, `test_spec.py`, `test_cli.py`.

## Configuración vía variables de entorno

No hardcodear valores configurables. Usar:

| Variable | Por defecto | Uso |
| --- | --- | --- |
| `MNEMO_PORT` | `8778` | Puerto del servidor y del CLI HTTP |
| `MNEMO_API` | `http://127.0.0.1:8778` | URL base del CLI HTTP |
| `MNEMO_DB` | `app/data/mnemo.db` | Ruta del SQLite |
| `MNEMO_DICT_FILE` | `app/data/allwords.txt` | Wordlist fuente para el índice |
| `MNEMO_CAPICUA_INCREMENTAR_MAGNITUD` | `NO` | Permite incrementar el orden de magnitud en el vecino capicúa superior (`1`/`true`/`yes` → SÍ); en NO envuelve a la misma cantidad de dígitos (`9999` → `0000`) |

## Qué nunca hacer

- **No commitear artefactos generados**: `app/data/*.db` y
  `app/data/allwords.txt` están en `.gitignore`; también `.venv/`, `__pycache__/`
  y `.pytest_cache/`. `make db` regenera todo.
- **No introducir secretos** ni logs de claves/tokens.
- **No añadir comentarios al código** salvo que se pidan explícitamente.
- **No cambiar el idioma**: UI, CLI y mensajes de la app en español;
  README y docs en inglés; mensajes de commit en el estilo ya usado.
- **No alterar la rama ni hacer push** salvo petición explícita del usuario.

## Idioma de los commits

Mensajes en español, imperativo breve, prefijo descriptivo (p. ej.
`backend: ...`, `frontend: ...`, `cli: ...`). Revisa `git log --oneline` para
seguir el estilo existente.
