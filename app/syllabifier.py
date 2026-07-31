"""RAE-based Spanish syllabification (rule-based, no external deps)."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby

VOWELS = "aeiouáéíóúü"
STRONG = "aeoáéóíú"
WEAK = "iuüy"
DIGRAPHS = {"ch", "ll", "rr"}
ALLOWED_ONSETS = {
    "bl", "br", "cl", "cr", "dr", "fl", "fr",
    "gl", "gr", "pl", "pr", "tl", "tr",
    *DIGRAPHS,
}
_ACCENT_STRIP = str.maketrans("áéíóúüÁÉÍÓÚÜ", "aeiouuAEIOUU")


def strip_accents(text: str) -> str:
    return text.translate(_ACCENT_STRIP)


def normalize_letters(text: str) -> str:
    return strip_accents(text).lower()


@dataclass
class SyllableResult:
    word: str
    syllables: list[str]
    initials: str
    stress_index: int
    syllable_count: int


def _classify(word: str) -> list[tuple[str, str]]:
    """Return ('V'|'C', char) tokens. 'y' is vowel unless followed by a vowel."""
    out: list[tuple[str, str]] = []
    for i, ch in enumerate(word):
        if ch in VOWELS:
            out.append(("V", ch))
        elif ch == "y":
            nxt = word[i + 1] if i + 1 < len(word) else ""
            if nxt and nxt in VOWELS + "y":
                out.append(("C", ch))
            else:
                out.append(("V", ch))
        elif ch.isalpha():
            out.append(("C", ch))
    return out


def _is_weak(ch: str) -> bool:
    return ch in WEAK


def _is_strong(ch: str) -> bool:
    return ch in STRONG


def _is_diphthong(a: str, b: str) -> bool:
    return (_is_weak(a) and _is_weak(b)) or (
        _is_weak(a) and _is_strong(b)
    ) or (_is_strong(a) and _is_weak(b))


def _is_triphthong(a: str, b: str, c: str) -> bool:
    return _is_weak(a) and _is_weak(c) and b in "aeoáéó"


def _split_run(run: list[str]) -> list[list[str]]:
    """Split a maximal vowel run into syllable nuclei (diphthongs/triphthongs)."""
    out: list[list[str]] = []
    i = 0
    while i < len(run):
        if (
            i + 2 < len(run)
            and _is_triphthong(run[i], run[i + 1], run[i + 2])
        ):
            out.append(run[i : i + 3])
            i += 3
        elif i + 1 < len(run) and _is_diphthong(run[i], run[i + 1]):
            out.append(run[i : i + 2])
            i += 2
        else:
            out.append([run[i]])
            i += 1
    return out


def _consonant_units(run: list[str]) -> list[str]:
    """Merge digraphs (ch, ll, rr) into single units."""
    units: list[str] = []
    i = 0
    while i < len(run):
        pair = run[i] + run[i + 1] if i + 1 < len(run) else run[i]
        if pair in DIGRAPHS:
            units.append(pair)
            i += 2
        else:
            units.append(run[i])
            i += 1
    return units


def _split_cluster(units: list[str]) -> tuple[list[str], list[str]]:
    n = len(units)
    if n == 0:
        return [], []
    if n == 1:
        return [], units
    if n == 2:
        if "".join(units) in ALLOWED_ONSETS:
            return [], units
        return [units[0]], [units[1]]
    if n == 3:
        if "".join(units[1:]) in ALLOWED_ONSETS:
            return [units[0]], units[1:]
        return units[:2], [units[2]]
    return units[:2], units[2:]


def _stress_index(syllables: list[str], word: str) -> int:
    for idx, syl in enumerate(syllables):
        if any(ch in "áéíóú" for ch in syl):
            return idx
    if len(syllables) == 1:
        return 0
    if word[-1] in "aeiouáéíóúüns":
        return len(syllables) - 2
    return len(syllables) - 1


def syllabify(word: str) -> list[str]:
    """Syllabify a lowercase Spanish word; raises ValueError if no vowels."""
    word = word.lower()
    tokens = _classify(word)
    if not any(kind == "V" for kind, _ in tokens):
        raise ValueError(f"no vowels found in word: {word!r}")

    segments = [
        (kind, [ch for _, ch in group])
        for kind, group in groupby(tokens, key=lambda t: t[0])
    ]

    nuclei: list[list[str]] = []
    between: list[list[str]] = [[]]
    for kind, chars in segments:
        if kind == "V":
            for nucleus in _split_run(chars):
                nuclei.append(nucleus)
                between.append([])
        else:
            between[-1] = list(chars)

    syllables: list[str] = []
    leading: list[str] = between[0]
    for i, nucleus in enumerate(nuclei):
        between_run = between[i + 1]
        if i == len(nuclei) - 1:
            syllables.append("".join(leading + nucleus + between_run))
        else:
            left, right = _split_cluster(_consonant_units(between_run))
            syllables.append("".join(leading + nucleus + left))
            leading = right
    return syllables


def analyze(word: str) -> SyllableResult:
    syllables = syllabify(word)
    initials = "".join(syl[0].upper().translate(_ACCENT_STRIP) for syl in syllables)
    return SyllableResult(
        word=word,
        syllables=syllables,
        initials=initials,
        stress_index=_stress_index(syllables, word),
        syllable_count=len(syllables),
    )
