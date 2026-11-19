PYTHON ?= $(if $(wildcard .venv/bin/python),$(CURDIR)/.venv/bin/python,python3)
NPM ?= npm
PYTHON_PATHS = backend agent tests docs/api/scripts frontend/tests
.DEFAULT_GOAL := run

.PHONY: connect redis agent review requeue sweep photos run api build serve test test-ui test-connected lint format

connect:
	$(PYTHON) -m backend.badoo_api.connect

# Fila do watcher (REDIS_URL=redis://127.0.0.1:6379/0). Valkey ou Redis, dados
# persistidos em .config/badoo_bot/redis, só em loopback.
REDIS_SERVER ?= $(shell command -v valkey-server || command -v redis-server)
redis:
	mkdir -p .config/badoo_bot/redis
	$(REDIS_SERVER) --bind 127.0.0.1 --port 6379 --dir $(CURDIR)/.config/badoo_bot/redis --appendonly yes --save ""

# Agente (outro terminal, com make redis e make api rodando). Lê o .env.
# Dependências: pip install -r requirements-agent.txt
agent:
	$(PYTHON) -m agent run

# Aprovar/editar/rejeitar rascunhos no terminal.
review:
	$(PYTHON) -m agent review

# Gera de novo os rascunhos não enviados (após mudar prompt/modelo).
# make requeue FRESH=1 também apaga o cache das análises e personas.
requeue:
	$(PYTHON) -m agent requeue $(if $(FRESH),--fresh)

# Matches sem conversa e conversas sem resposta viram jobs (precisa do make api
# e do make agent rodando). make sweep FRESH=1 refaz análises e julgamentos.
sweep:
	$(PYTHON) -m agent sweep $(if $(FRESH),--fresh)

# Frontend: demonstração e conexão opcional com a API local.
# Analisa com IA as fotos autorizadas da pasta (.config/badoo_bot/photos) e
# grava photos.json. make photos FORCE=1 refaz todas as descrições.
photos:
	$(PYTHON) -m agent photos $(if $(FORCE),--force)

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
