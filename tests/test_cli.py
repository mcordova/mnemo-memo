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
