"""FastAPI application implementing spec/openapi.yaml."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
import re

from fastapi import FastAPI, HTTPException, Query, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import db
from app.db import DuplicateWordError

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.ensure_db()
    yield


app = FastAPI(
    title="mnemo-memo API",
    version="0.1.0",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


class Match(BaseModel):
    word: str
    syllables: list[str]
    initials: str
    syllable_count: int
    stress_index: int
    match: str


class MnemoResponse(BaseModel):
    origin: str
    letters: str
    mode: str
    count: int
    matches: list[Match]


class PlateAnalysis(BaseModel):
    plate: str
    letters: str
    mnemonic: MnemoResponse | None = None


class Word(BaseModel):
    id: int
    word: str
    syllables: list[str]
    initials: str
    syllable_count: int
    stress_index: int


class WordCreate(BaseModel):
    word: str = Field(min_length=1, max_length=64)
    syllables: list[str] | None = None


class WordUpdate(BaseModel):
    syllables: list[str] = Field(min_length=1)


class WordList(BaseModel):
    items: list[Word]
    total: int
    page: int
    per_page: int


class Stats(BaseModel):
    word_count: int
    syllable_count: int
    initial_sequences: int
    coverage: dict[str, int]
    db_source: str | None
    built_at: str | None


class RebuildResponse(BaseModel):
    ok: bool
    words_indexed: int
    source: str
    built_at: str


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError) -> JSONResponse:
    parts = []
    for error in exc.errors():
        loc = ".".join(str(p) for p in error["loc"] if p != "body")
        parts.append(f"{loc}: {error['msg']}")
    return JSONResponse(status_code=422, content={"detail": "; ".join(parts)})


@app.get("/health", response_model=dict, tags=["meta"])
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/v1/mnemo/{letters}", response_model=MnemoResponse, tags=["mnemo"])
def mnemo_search(
    letters: str,
    origin: str | None = Query(default=None, max_length=32),
    limit: int = Query(default=10, ge=1, le=50),
) -> MnemoResponse:
    normalized = db.normalize_plate(letters)
    if not normalized or len(normalized) > 8:
        raise HTTPException(status_code=422, detail="letters must be 1-8 latin letters")
    mode, matches = db.search_mnemo(normalized, limit)
    return MnemoResponse(
        origin=origin or letters,
        letters=normalized,
        mode=mode,
        count=len(matches),
        matches=[
            Match(match=mode, **m) for m in matches
        ],
    )


PLATE_LETTERS_RE = re.compile(r"^[A-ZÑ]{1,8}$")


@app.get(
    "/api/v1/plates/{plate}",
    response_model=PlateAnalysis,
    response_model_exclude_none=True,
    tags=["mnemo"],
)
def analyze_plate(
    plate: str,
    include_mnemonic: bool = Query(default=False),
    limit: int = Query(default=10, ge=1, le=50),
) -> PlateAnalysis:
    normalized = db.normalize_plate(plate)
    if not normalized:
        raise HTTPException(status_code=422, detail="no letters found in plate")
    if not PLATE_LETTERS_RE.match(normalized):
        raise HTTPException(status_code=422, detail="letters must be 1-8 latin letters (A-Z, Ñ)")
    mnemonic = None
    if include_mnemonic:
        mode, matches = db.search_mnemo(normalized, limit)
        mnemonic = MnemoResponse(
            origin=plate,
            letters=normalized,
            mode=mode,
            count=len(matches),
            matches=[Match(match=mode, **m) for m in matches],
        )
    return PlateAnalysis(plate=plate, letters=normalized, mnemonic=mnemonic)


@app.get("/api/v1/words/{word}", response_model=Word, tags=["dictionary"])
def word_lookup(word: str) -> Word:
    result = db.get_word(word)
    if not result:
        raise HTTPException(status_code=404, detail=f"word not found: {word!r}")
    return Word(**result)


class Syllabified(BaseModel):
    word: str
    syllables: list[str]
    initials: str
    stress_index: int
    syllable_count: int


@app.get("/api/v1/syllabify/{word}", response_model=Syllabified, tags=["dictionary"])
def syllabify(word: str) -> Syllabified:
    from app.syllabifier import analyze

    try:
        result = analyze(word)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return Syllabified(
        word=result.word,
        syllables=result.syllables,
        initials=result.initials,
        stress_index=result.stress_index,
        syllable_count=result.syllable_count,
    )


@app.get("/api/v1/stats", response_model=Stats, tags=["dictionary"])
def stats() -> Stats:
    return Stats(**db.get_stats())


@app.get("/api/v1/admin/words", response_model=WordList, tags=["admin"])
def admin_list_words(
    q: str | None = None,
    initials: str | None = None,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=200),
) -> WordList:
    return WordList(**db.list_words(q, initials, page, per_page))


@app.post("/api/v1/admin/words", response_model=Word, status_code=status.HTTP_201_CREATED, tags=["admin"])
def admin_add_word(payload: WordCreate) -> Word:
    try:
        result = db.add_word(payload.word, payload.syllables)
    except DuplicateWordError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return Word(**result)


@app.put("/api/v1/admin/words/{word_id}", response_model=Word, tags=["admin"])
def admin_update_word(word_id: int, payload: WordUpdate) -> Word:
    try:
        result = db.update_word(word_id, payload.syllables)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    if not result:
        raise HTTPException(status_code=404, detail=f"word id not found: {word_id}")
    return Word(**result)


@app.delete("/api/v1/admin/words/{word_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["admin"])
def admin_delete_word(word_id: int) -> Response:
    if not db.delete_word(word_id):
        raise HTTPException(status_code=404, detail=f"word id not found: {word_id}")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/api/v1/admin/rebuild", response_model=RebuildResponse, tags=["admin"])
def admin_rebuild() -> RebuildResponse:
    return RebuildResponse(**db.rebuild())


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/admin", include_in_schema=False)
def admin_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "admin.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
