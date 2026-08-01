from app.capicua import es_capicua, extraer_digitos, vecino_inferior, vecino_superior


def test_extraer_digitos_matricula_con_letras():
    assert extraer_digitos("1234 BCD") == "1234"


def test_extraer_digitos_ceros_iniciales():
    assert extraer_digitos("0123 BCD") == "0123"


def test_extraer_digitos_sin_numeros():
    assert extraer_digitos("BCD") == ""


def test_es_capicua_numero_capicua():
    assert es_capicua(1221)


def test_es_capicua_numero_no_capicua():
    assert not es_capicua(1234)


def test_es_capicua_un_solo_digito():
    assert es_capicua(5)


def test_es_capicua_ceros_iniciales_palindromo():
    assert es_capicua("0550")


def test_es_capicua_sin_ceros_iniciales_no_capicua():
    assert not es_capicua("550")


def test_es_capicua_ignorando_ceros_iniciales():
    assert not es_capicua("0550", considerar_ceros_iniciales=False)


def test_vecinos_1234():
    assert vecino_inferior(1234) == 1221
    assert vecino_superior(1234) == 1331
    assert 1234 - vecino_inferior(1234) == 13
    assert vecino_superior(1234) - 1234 == 97


def test_vecino_sin_inferior():
    assert vecino_inferior(9) is None
    assert vecino_superior(9) == 0
    assert 9 - vecino_superior(9) == 9


def test_vecinos_123():
    assert vecino_inferior(123) == 121
    assert vecino_superior(123) == 131
    assert 123 - vecino_inferior(123) == 2
    assert vecino_superior(123) - 123 == 8


def test_vecinos_cambio_de_longitud():
    assert vecino_inferior(1000) == 999
    assert vecino_superior(99) == 0
    assert vecino_superior(99, incrementar_magnitud=True) == 101
    assert vecino_superior(1000) == 1001


def test_envoltorio_sin_incremento():
    assert vecino_superior(9999) == 0
    assert vecino_superior(9) == 0


def test_incremento_de_magnitud_permitido():
    assert vecino_superior(9999, incrementar_magnitud=True) == 10001
    assert vecino_superior(9, incrementar_magnitud=True) == 11


def test_ancho_con_ceros_iniciales():
    assert vecino_superior(999, largo=4) == 1001
    assert vecino_superior(99, largo=2) == 0


def test_vecinos_pequenos():
    assert vecino_inferior(10) == 9
    assert vecino_superior(12) == 22
