# mnemo-memo

Mnemonic words for Spanish license plates (matrículas).

Given the letters of a plate (e.g. `1234 BCD` → `BCD`), the app returns Spanish
words whose syllables start with those letters, in order:

```
BCD  →  be-ca-do   (bé, cá, dó… ¡fácil de recordar!)
KLM  →  ki-ló-me-tro
```

Built **spec-driven**: the API contract lives in [`spec/openapi.yaml`](spec/openapi.yaml)
and the backend is implemented and *conformance-tested* against it with
[schemathesis](https://schemathesis.readthedocs.io/).

## Stack

- **Backend**: FastAPI + SQLite (no ORM).
- **Frontend**: vanilla HTML + CSS + JS (búsqueda + panel de administración).
- **CLI**: same API from the console, with an `--offline` mode that reads the
  SQLite index directly.
- **Syllabification**: rule-based RAE Spanish syllabifier in pure Python
  (`app/syllabifier.py`), no external dependencies.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
make db                 # downloads the Spanish wordlist + builds app/data/mnemo.db
make serve              # http://127.0.0.1:8778 (puerto configurable)
```

`make db` downloads the RAE-derived wordlist (~1 MB) from
`JorgeDuenasLerin/diccionario-espanol-txt` into `app/data/allwords.txt` and
indexes ~92,000 words. To use your own dictionary, point at a plain-text file
(one word per line, lowercase or not, accents allowed):

```bash
MNEMO_DICT_FILE=/path/to/mis_palabras.txt .venv/bin/python -m app.data.build_db
```

## Usage

### Web

- `http://127.0.0.1:8778/` — busca palabras por matrícula (con pronunciación
  por voz).
- `http://127.0.0.1:8778/admin` — administra el diccionario: añade, corrige o
  elimina palabras, consulta estadísticas y reconstruye el índice.
- `http://127.0.0.1:8778/docs` — Swagger UI (FastAPI) para explorar la API.

### Console

```bash
.venv/bin/python cli/mnemo.py BCD                    # contra la API (servidor activo)
.venv/bin/python cli/mnemo.py "1234 BCD" --limit 5   # con matrícula completa
.venv/bin/python cli/mnemo.py --offline BCD          # sin servidor, lee el SQLite
.venv/bin/python cli/mnemo.py --stats                # estadísticas
.venv/bin/python cli/mnemo.py --add becado           # añadir palabra
.venv/bin/python cli/mnemo.py --delete 42            # eliminar por id
```

### API

| Método | Ruta | Descripción |
| --- | --- | --- |
| GET | `/health` | Salud del servicio |
| GET | `/api/v1/mnemo/{letters}` | Palabras mnemotécnicas para unas letras |
| GET | `/api/v1/plates/{plate}` | Analiza una matrícula (extrae las letras); `?include=mnemonic` embebe además las palabras |
| GET | `/api/v1/words/{word}` | Consulta una palabra del diccionario |
| GET | `/api/v1/syllabify/{word}` | Silabeo (previsualización, RAE) |
| GET | `/api/v1/stats` | Estadísticas del diccionario |
| GET | `/api/v1/admin/words` | Listar/buscar palabras |
| POST | `/api/v1/admin/words` | Añadir palabra |
| PUT | `/api/v1/admin/words/{id}` | Corregir sílabas |
| DELETE | `/api/v1/admin/words/{id}` | Eliminar palabra |
| POST | `/api/v1/admin/rebuild` | Reindexar desde el archivo fuente |

## Spec-driven workflow

1. `spec/openapi.yaml` es la única fuente de verdad del contrato.
2. Para cambiar la API: edita el spec → implementa en `app/main.py` →
   ejecuta los tests.
3. Conformance: `tests/test_spec.py` arranca la app y la somete a schemathesis
   con el spec como referencia (respuestas, códigos de estado, esquemas).

```bash
make lint               # openapi-spec-validator
make test               # pytest (unit + API + schemathesis conformance)
make test-spec          # solo conformance schemathesis
```

> Nota: los checks de schemathesis `negative_data_rejection` y
> `positive_data_acceptance` están desactivados: FastAPI acepta parámetros de
> query desconocidos y las reglas de negocio rechazan datos que el spec
> considera sintácticamente válidos.

## Estructura

```
spec/openapi.yaml        # contrato OpenAPI (fuente de verdad)
app/
  main.py                # FastAPI app + rutas
  db.py                  # capa de acceso a SQLite
  syllabifier.py         # silabeador RAE
  data/build_db.py       # palabra -> índice SQLite
  data/mnemo.db          # SQLite generado (gitignored)
cli/mnemo.py             # cliente de consola (HTTP + --offline)
static/                  # index.html / admin.html / app.js / admin.js / style.css
tests/                   # unit, API y conformance
Makefile                 # setup, db, serve, test, lint
```

## Matching

- Primero se buscan coincidencias **exactas**: palabra con exactamente N
  sílabas, donde la sílaba i empieza por la letra i.
- Si no hay, se devuelven palabras **más largas** cuyo inicio de sílabas es un
  prefijo de las letras.
- Letras raras como `X`, `K`, `Ñ` o `W` tienen poca cobertura en español:
  usa el panel de administración para añadir palabras a medida.

## Variables de entorno

| Variable | Por defecto | Descripción |
| --- | --- | --- |
| `MNEMO_PORT` | `8778` | Puerto del servidor (`make serve`) y del CLI en modo HTTP |
| `MNEMO_API` | `http://127.0.0.1:8778` | URL base del CLI en modo HTTP |
| `MNEMO_DB` | `app/data/mnemo.db` | Ruta de la base SQLite |
| `MNEMO_DICT_FILE` | `app/data/allwords.txt` | Archivo fuente de palabras |
| `MNEMO_CAPICUA_INCREMENTAR_MAGNITUD` | `NO` | Permite al CLI incrementar el orden de magnitud al buscar el vecino capicúa superior (`1`/`true`/`yes` → SÍ; por defecto envuelve a la misma cantidad de dígitos, p. ej. `9999` → `0000`) |

Ejemplo con otro puerto:

```bash
MNEMO_PORT=9000 make serve
MNEMO_PORT=9000 .venv/bin/python cli/mnemo.py BCD
```

## Datos del diccionario

El índice se construye desde
[`JorgeDuenasLerin/diccionario-espanol-txt`](https://github.com/JorgeDuenasLerin/diccionario-espanol-txt),
una lista derivada del diccionario de la RAE con formas y flexiones (~92k
palabras). Puedes sustituirla por tu propia lista en cualquier momento y
reconstruir el índice desde `/admin` o con `make db`.
