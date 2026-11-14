PYTHON ?= $(if $(wildcard .venv/bin/python),$(CURDIR)/.venv/bin/python,python3)
NPM ?= npm
PYTHON_PATHS = backend tests docs/api/scripts frontend/tests
.DEFAULT_GOAL := run

.PHONY: connect run api build serve test test-ui test-connected lint format

connect:
	$(PYTHON) -m backend.badoo_api.connect

# Frontend: demonstração e conexão opcional com a API local.
run:
	$(NPM) --prefix frontend run dev

api:
	$(PYTHON) -m uvicorn backend.badoo_api.main:create_app --factory --host 127.0.0.1 --port 8000 --workers 1 --env-file .env --no-access-log

build:
	$(NPM) --prefix frontend run build

serve: build api

test:
	$(PYTHON) -m pytest tests

# Requer o frontend em execução em outro terminal (make run).
test-ui:
	$(PYTHON) frontend/tests/smoke.py

# Build pronto; o teste inicia e encerra seu próprio servidor com dados fictícios.
test-connected: build
	$(PYTHON) frontend/tests/connected_smoke.py

lint:
	flake8 $(PYTHON_PATHS)

format:
	black $(PYTHON_PATHS)
