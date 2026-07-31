import os
import subprocess
import sys
from pathlib import Path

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
