#!/usr/bin/env python3
"""mnemo CLI: consulta la API de mnemo-memo desde la consola.

Modo HTTP (por defecto): habla con el backend FastAPI.
Modo --offline: lee el índice SQLite directamente, sin servidor.

Ejemplos:
  python cli/mnemo.py BCD
  python cli/mnemo.py 1234 BCD --limit 5
  python cli/mnemo.py --offline BCD
  python cli/mnemo.py --stats
  python cli/mnemo.py --add becado
  python cli/mnemo.py --delete 42
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_PORT = os.environ.get("MNEMO_PORT", "8778")
BASE_URL = f"http://127.0.0.1:{DEFAULT_PORT}"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _http(base_url: str, method: str, path: str, body: dict | None = None) -> dict | bytes:
    url = base_url.rstrip("/") + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read()).get("detail", str(exc))
        except Exception:
            detail = str(exc)
        sys.exit(f"error {exc.code}: {detail}")


VERDE = "\033[92m"
RESET = "\033[0m"


def _color(texto: str) -> str:
    if not sys.stdout.isatty():
        return texto
    return f"{VERDE}{texto}{RESET}"


def _incrementar_magnitud() -> bool:
    valor = os.environ.get("MNEMO_CAPICUA_INCREMENTAR_MAGNITUD", "").strip().lower()
    return valor in {"1", "true", "yes"}


def _print_capicua(texto: str) -> None:
    from app.capicua import es_capicua, extraer_digitos, vecino_inferior, vecino_superior

    digitos = extraer_digitos(texto)
    if not digitos:
        return
    ancho = len(digitos)
    numero = int(digitos)
    if es_capicua(digitos):
        print(f"Números: {_color(digitos)}  Capicúa!")
        return
    inferior = vecino_inferior(numero)
    superior = vecino_superior(
        numero,
        largo=ancho,
        incrementar_magnitud=_incrementar_magnitud(),
    )
    cercano = (
        inferior is not None and numero - inferior <= superior - numero
    )
    print(f"Números: {digitos}  No es capicúa.")
    if inferior is None:
        print("  sin vecino inferior por abajo")
        print(f"  {_color(f'por arriba {str(superior).zfill(ancho)} (diferencia {superior - numero})')}")
    else:
        linea_abajo = f"por abajo {str(inferior).zfill(ancho)} (diferencia -{numero - inferior})"
        linea_arriba = f"por arriba {str(superior).zfill(ancho)} (diferencia {superior - numero})"
        print(f"  {_color(linea_abajo) if cercano else linea_abajo}")
        print(f"  {_color(linea_arriba) if not cercano else linea_arriba}")


def _print_word(match: dict, letters: str) -> None:
    syllables = "-".join(match["syllables"])
    flag = "  (exacta)" if match["match"] == "exact" else f"  (más larga, iniciales {match['initials']})"
    print(f"  {syllables:<28} {flag}")


def _search_http(base_url: str, letters: str, limit: int, origin: str | None) -> None:
    path = f"/api/v1/mnemo/{letters}?limit={limit}"
    if origin:
        path += f"&origin={urllib.parse.quote(origin)}"
    body = _http(base_url, "GET", path)
    print(f"Matrícula: {body['origin']}  →  letras: {body['letters']} ({body['mode']})")
    if not body["matches"]:
        print("  Sin resultados. Prueba a añadir palabras desde /admin.")
        return
    for m in body["matches"]:
        _print_word(m, body["letters"])


def _search_offline(letters: str, limit: int, origin: str | None) -> None:
    from app import db

    normalized = db.normalize_plate(letters)
    mode, matches = db.search_mnemo(normalized, limit)
    print(f"Matrícula: {origin or letters}  →  letras: {normalized} ({mode})")
    if not matches:
        print("  Sin resultados. Prueba a añadir palabras desde /admin.")
        return
    for m in matches:
        _print_word({**m, "match": mode}, normalized)


def _search_http_plate(base_url: str, plate: str, limit: int) -> None:
    path = f"/api/v1/plates/{urllib.parse.quote(plate)}?include_mnemonic=true&limit={limit}"
    body = _http(base_url, "GET", path)
    mnemonic = body["mnemonic"]
    print(f"Matrícula: {body['plate']}  →  letras: {mnemonic['letters']} ({mnemonic['mode']})")
    if not mnemonic["matches"]:
        print("  Sin resultados. Prueba a añadir palabras desde /admin.")
        return
    for m in mnemonic["matches"]:
        _print_word(m, mnemonic["letters"])


def cmd_search(args: argparse.Namespace) -> None:
    if args.offline:
        _search_offline(args.letters, args.limit, args.origin)
    elif args.letters.isalpha():
        _search_http(args.base_url, args.letters.upper(), args.limit, args.origin)
    else:
        _search_http_plate(args.base_url, args.letters, args.limit)
    _print_capicua(args.letters)


def cmd_stats(args: argparse.Namespace) -> None:
    if args.offline:
        from app import db

        s = db.get_stats()
        print(f"palabras: {s['word_count']}")
        print(f"sílabas:  {s['syllable_count']}")
        print(f"combinaciones de iniciales: {s['initial_sequences']}")
        print(f"origen:   {s['db_source']}")
        print(f"generado: {s['built_at']}")
        return
    s = _http(args.base_url, "GET", "/api/v1/stats")
    print(f"palabras: {s['word_count']}")
    print(f"sílabas:  {s['syllable_count']}")
    print(f"combinaciones de iniciales: {s['initial_sequences']}")
    print(f"origen:   {s['db_source']}")
    print(f"generado: {s['built_at']}")


def cmd_add(args: argparse.Namespace) -> None:
    if args.offline:
        from app import db

        word = db.add_word(args.word, args.syllables.split("-") if args.syllables else None)
        print(f"Añadida {word['word']} → {word['initials']} ({'-'.join(word['syllables'])})")
        return
    body: dict = {"word": args.word}
    if args.syllables:
        body["syllables"] = args.syllables.split("-")
    word = _http(args.base_url, "POST", "/api/v1/admin/words", body)
    print(f"Añadida {word['word']} → {word['initials']} ({'-'.join(word['syllables'])})")


def cmd_delete(args: argparse.Namespace) -> None:
    if args.offline:
        from app import db

        ok = db.delete_word(args.id)
        print("Eliminada." if ok else f"id no encontrado: {args.id}")
        return
    _http(args.base_url, "DELETE", f"/api/v1/admin/words/{args.id}")
    print("Eliminada.")


def cmd_rebuild(args: argparse.Namespace) -> None:
    if args.offline:
        from app import db

        r = db.rebuild()
        print(f"Reconstruido: {r['words_indexed']} palabras desde {r['source']}")
        return
    r = _http(args.base_url, "POST", "/api/v1/admin/rebuild")
    print(f"Reconstruido: {r['words_indexed']} palabras desde {r['source']}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="mnemo", description=__doc__)
    parser.add_argument(
        "--base-url",
        default=None,
        help="URL de la API (por defecto: $MNEMO_API o " + BASE_URL + ")",
    )
    parser.add_argument("--offline", action="store_true", help="Leer el SQLite directamente sin servidor.")
    parser.add_argument("--limit", type=int, default=10, help="Número máximo de resultados (búsqueda).")
    parser.add_argument("--origin", default=None, help="Texto original mostrado en la respuesta (búsqueda).")
    parser.add_argument("letters", nargs="*", default=None, help="Letras de la matrícula, p. ej. BCD")
    parser.add_argument("--stats", action="store_true", help="Mostrar estadísticas del diccionario.")
    parser.add_argument("--add", metavar="WORD", default=None, help="Añadir una palabra al diccionario.")
    parser.add_argument("--syllables", default=None, help="Sílabas manuales separadas por guiones (con --add).")
    parser.add_argument("--delete", metavar="ID", type=int, default=None, help="Eliminar una palabra por id.")
    parser.add_argument("--rebuild", action="store_true", help="Reconstruir el índice desde el archivo fuente.")

    args = parser.parse_args()
    args.base_url = args.base_url or os.environ.get("MNEMO_API") or BASE_URL

    if args.stats:
        cmd_stats(args)
    elif args.add:
        args.word = args.add
        cmd_add(args)
    elif args.delete is not None:
        args.id = args.delete
        cmd_delete(args)
    elif args.rebuild:
        cmd_rebuild(args)
    elif args.letters:
        args.letters = " ".join(args.letters) if isinstance(args.letters, list) else args.letters
        cmd_search(args)
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == "__main__":
    main()
