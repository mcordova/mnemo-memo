"""Análisis de capicúa de la parte numérica de una matrícula."""

from __future__ import annotations

DIGITOS = "0123456789"


def extraer_digitos(texto: str) -> str:
    return "".join(ch for ch in texto if ch in DIGITOS)


def es_capicua(valor: int | str, considerar_ceros_iniciales: bool = True) -> bool:
    digitos = str(valor)
    if not considerar_ceros_iniciales:
        digitos = digitos.lstrip("0") or "0"
    return digitos == digitos[::-1]


def _palindromo_desde_mitad(mitad: str, largo: int) -> int:
    return int(mitad + mitad[: largo // 2][::-1])


def vecino_inferior(n: int) -> int | None:
    if n < 10:
        return None
    s = str(n)
    largo = len(s)
    mitad = s[: (largo + 1) // 2]
    candidato = _palindromo_desde_mitad(mitad, largo)
    if candidato < n:
        return candidato
    nueva_mitad = str(int(mitad) - 1)
    if nueva_mitad == "0" or len(nueva_mitad) < len(mitad):
        return int("9" * (largo - 1))
    return _palindromo_desde_mitad(nueva_mitad, largo)


def vecino_superior(
    n: int,
    largo: int | None = None,
    incrementar_magnitud: bool = False,
) -> int:
    ancho = largo if largo is not None else len(str(n))
    s = str(n)
    digitos = len(s)
    mitad = s[: (digitos + 1) // 2]
    candidato = _palindromo_desde_mitad(mitad, digitos)
    if candidato > n:
        resultado = candidato
    else:
        nueva_mitad = str(int(mitad) + 1)
        if len(nueva_mitad) > len(mitad):
            resultado = int("1" + "0" * (digitos - 1) + "1")
        else:
            resultado = _palindromo_desde_mitad(nueva_mitad, digitos)
    if not incrementar_magnitud and len(str(resultado)) > ancho:
        return 0
    return resultado
