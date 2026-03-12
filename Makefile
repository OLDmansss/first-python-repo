PYTHON ?= python
PIP ?= pip
UVICORN ?= uvicorn

install:
	$(PIP) install -r requirements.txt

dev:
	$(UVICORN) app.main:app --reload --host 0.0.0.0 --port 8000

run:
	$(UVICORN) app.main:app --host 0.0.0.0 --port 8000

test:
	$(PYTHON) -m pytest -q

test-auth:
	$(PYTHON) -m pytest -q tests/test_auth.py

test-device:
	$(PYTHON) -m pytest -q tests/test_devices.py

test-ticket:
	$(PYTHON) -m pytest -q tests/test_tickets.py

lint:
	$(PYTHON) -m compileall app tests

migrate:
	alembic upgrade head

seed:
	$(PYTHON) -m app.seed.seed_data

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f api

clean-test-db:
	$(PYTHON) -c "from pathlib import Path; p=Path('tests/test.db'); p.unlink(missing_ok=True)"
