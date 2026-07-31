VENV=.venv
PY=$(VENV)/bin/python
PIP=$(VENV)/bin/pip
MNEMO_PORT ?= 8778

.PHONY: setup deps db serve test test-spec lint clean

setup: .venv
	$(PIP) install -r requirements-dev.txt

deps: setup

db:
	$(PY) -m app.data.build_db

serve:
	$(VENV)/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port $(MNEMO_PORT)

test:
	$(PY) -m pytest tests -v

test-spec:
	$(PY) -m pytest tests/test_spec.py -v

lint:
	$(PY) -m openapi_spec_validator spec/openapi.yaml

clean:
	rm -rf .pytest_cache app/data/*.db app/data/*.pkl
