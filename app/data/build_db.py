"""Build the mnemo-memo SQLite dictionary index from a Spanish wordlist.

The wordlist can be:
  - a local file passed via --file or the MNEMO_DICT_FILE env var, or
  - the bundled download of the RAE-derived list (data/allwords.txt), fetched
    from JorgeDuenasLerin/diccionario-espanol-txt when missing.
"""

from __future__ import annotations

import argparse
import os
import sqlite3
import urllib.request
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from app.syllabifier import analyze, normalize_letters

DATA_DIR = Path(__file__).resolve().parent
DEFAULT_DICT_URL = (
    "https://raw.githubusercontent.com/JorgeDuenasLerin/"
    "diccionario-espanol-txt/master/data/allwords.txt"
)
DEFAULT_DICT_FILE = DATA_DIR / "allwords.txt"
DEFAULT_DB_FILE = DATA_DIR / "mnemo.db"

ALPHABET = set("abcdefghijklmnñopqrstuvwxyzáéíóúü")


def fetch_wordlist(dest: Path) -> Path:
    if dest.exists():
        return dest
    print(f"downloading wordlist -> {dest} ...")
    urllib.request.urlretrieve(DEFAULT_DICT_URL, dest)
    return dest


def clean_wordlist(path: Path) -> list[str]:
    words: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip().lower()
        if not line or line.startswith("-") or line.endswith("-"):
            continue
        for variant in line.split(","):
            variant = variant.strip()
            if not variant or not all(ch in ALPHABET for ch in variant):
                continue
            words.add(unicodedata.normalize("NFC", variant))
    return sorted(words)


def build(db_path: Path, dict_path: Path) -> dict:
    words = clean_wordlist(dict_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(
        """
        CREATE TABLE words (
            id INTEGER PRIMARY KEY,
            word TEXT NOT NULL UNIQUE,
            normalized TEXT NOT NULL,
            syllables TEXT NOT NULL,
            initials TEXT NOT NULL,
            syllable_count INTEGER NOT NULL,
            stress_index INTEGER NOT NULL
        );
        CREATE INDEX idx_words_initials ON words(initials);
        CREATE INDEX idx_words_normalized ON words(normalized);
        CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
        """
    )
    skipped = 0
    inserted = 0
    for word in words:
        try:
            result = analyze(word)
        except ValueError:
            skipped += 1
            continue
        conn.execute(
            "INSERT INTO words (word, normalized, syllables, initials, syllable_count, stress_index)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (word, normalize_letters(word), "|".join(result.syllables),
             result.initials, result.syllable_count, result.stress_index),
        )
        inserted += 1
    now = datetime.now(timezone.utc).isoformat()
    conn.executemany(
        "INSERT INTO meta (key, value) VALUES (?, ?)",
        [
            ("db_source", str(dict_path)),
            ("built_at", now),
            ("words_total", str(inserted)),
        ],
    )
    conn.commit()
    conn.close()
    return {"inserted": inserted, "skipped": skipped, "source": str(dict_path)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the mnemo-memo dictionary index.")
    parser.add_argument("--file", default=None, help="Path to a Spanish wordlist file.")
    parser.add_argument("--db", default=None, help="Output SQLite path.")
    args = parser.parse_args()

    dict_path = Path(args.file or os.environ.get("MNEMO_DICT_FILE") or DEFAULT_DICT_FILE)
    if not dict_path.exists() and not args.file and "MNEMO_DICT_FILE" not in os.environ:
        dict_path = fetch_wordlist(dict_path)
    db_path = Path(args.db or DEFAULT_DB_FILE)

    stats = build(db_path, dict_path)
    print(f"indexed {stats['inserted']} words ({stats['skipped']} skipped)")
    print(f"source: {stats['source']}")
    print(f"db: {db_path}")


if __name__ == "__main__":
    main()
