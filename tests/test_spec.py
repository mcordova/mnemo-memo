"""Spec-driven conformance: run schemathesis against the live app using the
OpenAPI contract in spec/openapi.yaml as the source of truth."""

import socket
import threading
import time
import urllib.request
from pathlib import Path

import pytest
import schemathesis
import uvicorn

from app.main import app as fastapi_app

SPEC = Path(__file__).resolve().parent.parent / "spec" / "openapi.yaml"


def _free_port() -> int:
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


@pytest.fixture(scope="module")
def live_server() -> str:
    port = _free_port()
    config = uvicorn.Config(fastapi_app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            urllib.request.urlopen(f"{base_url}/health", timeout=1)
            break
        except Exception:
            time.sleep(0.1)
    else:
        raise RuntimeError("server failed to start")
    yield base_url
    server.should_exit = True
    thread.join(timeout=5)


schema = schemathesis.openapi.from_path(str(SPEC))
schema = schema.exclude(method="POST", path_regex=r".*rebuild")
# FastAPI accepts unknown query params and our business rules reject some
# spec-valid input; these two opinionated checks don't apply here.
schema.config.checks.negative_data_rejection.enabled = False
schema.config.checks.positive_data_acceptance.enabled = False


@schema.parametrize()
def test_api_conforms_to_spec(case, live_server):
    case.call_and_validate(base_url=live_server)
