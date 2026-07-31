import os
import tempfile
from pathlib import Path

import pytest

_TEST_DIR = Path(tempfile.mkdtemp(prefix="mnemo-test-"))
os.environ["MNEMO_DB"] = str(_TEST_DIR / "mnemo_test.db")
os.environ["MNEMO_DICT_FILE"] = str(_TEST_DIR / "es_test.txt")

WORDS = """
becado
becada
bebible
elefante
caballo
murciélago
perro
hacha
país
día
libro
abrir
yate
camión
kilómetro
lámpara
monumento
"
"""


@pytest.fixture(scope="session", autouse=True)
def build_test_db():
    dict_file = Path(os.environ["MNEMO_DICT_FILE"])
    dict_file.write_text(WORDS, encoding="utf-8")
    from app.data.build_db import build
    from app.db import DB_PATH

    build(DB_PATH, dict_file)
