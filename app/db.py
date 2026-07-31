"""SQLite access layer for the mnemo-memo dictionary."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.data.build_db import DEFAULT_DB_FILE, DEFAULT_DICT_FILE, build as build_index
from app.syllabifier import analyze, normalize_letters

DB_PATH = Path(os.environ.get("MNEMO_DB", DEFAULT_DB_FILE))
DICT_PATH = Path(os.environ.get("MNEMO_DICT_FILE", DEFAULT_DICT_FILE))


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_word(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "word": row["word"],
        "syllables": row["syllables"].split("|"),
        "initials": row["initials"],
        "syllable_count": row["syllable_count"],
        "stress_index": row["stress_index"],
    }


def ensure_db() -> None:
    if not DB_PATH.exists():
        build_index(DB_PATH, DICT_PATH)


def normalize_plate(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalpha())


def search_mnemo(letters: str, limit: int = 10) -> tuple[str, list[dict]]:
    letters = normalize_plate(letters)
    conn = _connect()
    try:
        exact = conn.execute(
            "SELECT * FROM words WHERE initials = ? ORDER BY LENGTH(word), word LIMIT ?",
            (letters, limit),
        ).fetchall()
        if exact:
            return "exact", [_row_to_word(r) for r in exact]
        prefix = conn.execute(
            "SELECT * FROM words WHERE initials LIKE ? ORDER BY syllable_count, LENGTH(word), word LIMIT ?",
            (letters + "%", limit),
        ).fetchall()
        return "prefix", [_row_to_word(r) for r in prefix]
    finally:
        conn.close()


def get_word(word: str) -> dict | None:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT * FROM words WHERE normalized = ?",
            (normalize_letters(word),),
        ).fetchone()
        return _row_to_word(row) if row else None
    finally:
        conn.close()


def list_words(
    q: str | None = None,
    initials: str | None = None,
    page: int = 1,
    per_page: int = 20,
) -> dict:
    page = min(max(page, 1), 1_000_000)
    per_page = min(max(per_page, 1), 200)
    conn = _connect()
    try:
        where: list[str] = []
        params: list = []
        if q:
            where.append("(word LIKE ? OR normalized LIKE ?)")
            like = f"%{normalize_letters(q)}%"
            params.extend([f"%{q.lower()}%", like])
        if initials:
            where.append("initials = ?")
            params.append(normalize_plate(initials))
        clause = ("WHERE " + " AND ".join(where)) if where else ""
        total = conn.execute(f"SELECT COUNT(*) FROM words {clause}", params).fetchone()[0]
        rows = conn.execute(
            f"SELECT * FROM words {clause} ORDER BY word LIMIT ? OFFSET ?",
            [*params, per_page, (page - 1) * per_page],
        ).fetchall()
        return {
            "items": [_row_to_word(r) for r in rows],
            "total": total,
            "page": page,
            "per_page": per_page,
        }
    finally:
        conn.close()


class DuplicateWordError(Exception):
    pass


def add_word(word: str, syllables: list[str] | None = None) -> dict:
    word = word.strip().lower()
    if syllables:
        if "".join(syllables).lower() != word:
            raise ValueError("syllables do not reassemble the word")
    else:
        syllables = analyze(word).syllables
    result = analyze("".join(syllables))
    conn = _connect()
    try:
        try:
            cur = conn.execute(
                "INSERT INTO words (word, normalized, syllables, initials, syllable_count, stress_index)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (word, normalize_letters(word), "|".join(syllables),
                 result.initials, result.syllable_count, result.stress_index),
            )
        except sqlite3.IntegrityError as exc:
            raise DuplicateWordError(f"word already exists: {word!r}") from exc
        conn.commit()
        return _row_to_word(conn.execute(
            "SELECT * FROM words WHERE id = ?", (cur.lastrowid,)
        ).fetchone())
    finally:
        conn.close()


def update_word(word_id: int, syllables: list[str]) -> dict | None:
    if not 0 < word_id < 2**63:
        return None
    conn = _connect()
    try:
        row = conn.execute("SELECT * FROM words WHERE id = ?", (word_id,)).fetchone()
        if not row:
            return None
        if "".join(syllables).lower() != row["word"]:
            raise ValueError("syllables do not reassemble the word")
        result = analyze("".join(syllables))
        conn.execute(
            "UPDATE words SET syllables = ?, initials = ?, syllable_count = ?, stress_index = ?"
            " WHERE id = ?",
            ("|".join(syllables), result.initials, result.syllable_count,
             result.stress_index, word_id),
        )
        conn.commit()
        return _row_to_word(conn.execute(
            "SELECT * FROM words WHERE id = ?", (word_id,)
        ).fetchone())
    finally:
        conn.close()


def delete_word(word_id: int) -> bool:
    if not 0 < word_id < 2**63:
        return False
    conn = _connect()
    try:
        cur = conn.execute("DELETE FROM words WHERE id = ?", (word_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_stats() -> dict:
    conn = _connect()
    try:
        total = conn.execute("SELECT COUNT(*) FROM words").fetchone()[0]
        syllables = conn.execute("SELECT SUM(syllable_count) FROM words").fetchone()[0]
        seqs = conn.execute("SELECT COUNT(DISTINCT initials) FROM words").fetchone()[0]
        coverage = {
            row["letter"]: row["n"]
            for row in conn.execute(
                "SELECT substr(initials, 1, 1) AS letter, COUNT(*) AS n"
                " FROM words GROUP BY letter"
            )
        }
        source = conn.execute(
            "SELECT value FROM meta WHERE key = 'db_source'"
        ).fetchone()
        built_at = conn.execute(
            "SELECT value FROM meta WHERE key = 'built_at'"
        ).fetchone()
        return {
            "word_count": total,
            "syllable_count": syllables,
            "initial_sequences": seqs,
            "coverage": coverage,
            "db_source": source["value"] if source else None,
            "built_at": built_at["value"] if built_at else None,
        }
    finally:
        conn.close()


def rebuild() -> dict:
    stats = build_index(DB_PATH, DICT_PATH)
    return {
        "ok": True,
        "words_indexed": stats["inserted"],
        "source": stats["source"],
        "built_at": datetime.now(timezone.utc).isoformat(),
    }
