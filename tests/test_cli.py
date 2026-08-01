import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

import pytest
import uvicorn

from app.main import app as fastapi_app

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "cli" / "mnemo.py"


def run_cli(*args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    return subprocess.run(
        [sys.executable, str(CLI), "--offline", *args],
        capture_output=True,
        text=True,
        env=env,
    )


def run_cli_env(env_extra: dict, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(CLI), "--offline", *args],
        capture_output=True,
        text=True,
        env=env,
    )


def run_cli_pty(*args: str) -> tuple[int, str]:
    import pty

    master, slave = pty.openpty()
    env = dict(os.environ)
    proc = subprocess.Popen(
        [sys.executable, str(CLI), "--offline", *args],
        stdout=slave,
        stderr=slave,
        env=env,
    )
    os.close(slave)
    out = b""
    while True:
        try:
            chunk = os.read(master, 4096)
        except OSError:
            break
        if not chunk:
            break
        out += chunk
    os.close(master)
    proc.wait(timeout=30)
    return proc.returncode, out.decode(errors="replace")


@pytest.fixture(scope="module")
def server_base() -> str:
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    config = uvicorn.Config(fastapi_app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            urllib.request.urlopen(f"{base}/health", timeout=1)
            break
        except Exception:
            time.sleep(0.1)
    else:
        raise RuntimeError("server failed to start")
    yield base
    server.should_exit = True
    thread.join(timeout=5)


def run_cli_http(server_base: str, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["MNEMO_API"] = server_base
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        env=env,
    )


def test_cli_search_exact():
    result = run_cli("BCD")
    assert result.returncode == 0
    assert "be-ca-do" in result.stdout
    assert "(exact)" in result.stdout


def test_cli_search_full_plate():
    result = run_cli("1234", "BCD")
    assert result.returncode == 0
    assert "Matrícula: 1234 BCD" in result.stdout


def test_cli_search_no_results():
    result = run_cli("XXX")
    assert result.returncode == 0
    assert "Sin resultados" in result.stdout


def test_cli_stats():
    result = run_cli("--stats")
    assert result.returncode == 0
    assert "palabras:" in result.stdout


def test_cli_add_word():
    result = run_cli("--add", "zapapico")
    assert result.returncode == 0
    assert "ZPPC" in result.stdout


def test_cli_http_full_plate(server_base):
    result = run_cli_http(server_base, "1234", "BCD")
    assert result.returncode == 0
    assert "letras: BCD" in result.stdout
    assert "be-ca-do" in result.stdout


def test_cli_http_letters_only(server_base):
    result = run_cli_http(server_base, "BCD")
    assert result.returncode == 0
    assert "letras: BCD" in result.stdout
    assert "be-ca-do" in result.stdout


def test_cli_capicua_redirigida():
    result = run_cli("123321", "BCD")
    assert result.returncode == 0
    assert "Capicúa!" in result.stdout
    assert "\x1b[" not in result.stdout


def test_cli_capicua_ceros_iniciales():
    result = run_cli("0550", "BCD")
    assert result.returncode == 0
    assert "Capicúa!" in result.stdout
    assert "No es capicúa" not in result.stdout


def test_cli_no_capicua_vecinos():
    result = run_cli("1234", "BCD")
    assert result.returncode == 0
    assert "No es capicúa" in result.stdout
    assert "por abajo 1221 (diferencia -13)" in result.stdout
    assert "por arriba 1331 (diferencia 97)" in result.stdout


def test_cli_vecinos_ancho_con_ceros():
    result = run_cli("0123", "BCD")
    assert result.returncode == 0
    assert "No es capicúa" in result.stdout
    assert "por abajo 0121 (diferencia -2)" in result.stdout
    assert "por arriba 0131 (diferencia 8)" in result.stdout


def test_cli_envoltorio_sin_incremento():
    result = run_cli("0995", "BCD")
    assert result.returncode == 0
    assert "No es capicúa" in result.stdout
    assert "por abajo 0989 (diferencia -6)" in result.stdout
    assert "por arriba 0999 (diferencia 4)" in result.stdout


def test_cli_env_incrementar_magnitud():
    sin = run_cli("1234", "BCD")
    con = run_cli_env({"MNEMO_CAPICUA_INCREMENTAR_MAGNITUD": "1"}, "1234", "BCD")
    assert con.returncode == 0
    assert con.stdout == sin.stdout
    assert "por arriba 1331 (diferencia 97)" in con.stdout


def test_cli_sin_vecino_inferior():
    result = run_cli("09", "BCD")
    assert result.returncode == 0
    assert "sin vecino inferior por abajo" in result.stdout
    assert "por arriba 11 (diferencia 2)" in result.stdout


def test_cli_vecino_superior_mas_cercano():
    result = run_cli("1299", "BCD")
    assert result.returncode == 0
    assert "por abajo 1221 (diferencia -78)" in result.stdout
    assert "por arriba 1331 (diferencia 32)" in result.stdout


def test_cli_sin_digitos_no_analiza():
    result = run_cli("BCD")
    assert result.returncode == 0
    assert "Capicúa" not in result.stdout
    assert "No es capicúa" not in result.stdout


def test_cli_capicua_color_pty():
    returncode, out = run_cli_pty("123321", "BCD")
    assert returncode == 0
    assert "Capicúa!" in out
    assert "\x1b[92m" in out


def test_cli_http_capicua(server_base):
    result = run_cli_http(server_base, "1234", "BCD")
    assert result.returncode == 0
    assert "No es capicúa" in result.stdout
    assert "1221" in result.stdout
