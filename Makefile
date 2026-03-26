.PHONY: dev test migrate seed celery-default celery-ai celery-media evals lint format typecheck ci docker-up docker-down

# --- Development ---
dev:
	uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# --- Database ---
migrate:
	uv run python scripts/migrate.py upgrade

migrate-down:
	uv run python scripts/migrate.py downgrade

migrate-new:
	@read -p "Migration message: " msg; \
	uv run alembic revision --autogenerate -m "$$msg"

seed:
	uv run python scripts/seed_db.py

# --- Workers ---
celery-default:
	uv run celery -A src.infra.queue.celery_app worker -Q default -l info --concurrency=4

celery-ai:
	uv run celery -A src.infra.queue.celery_app worker -Q ai -l info --concurrency=2

celery-media:
	uv run celery -A src.infra.queue.celery_app worker -Q media -l info --concurrency=2

celery-beat:
	uv run celery -A src.infra.queue.celery_app beat -l info

flower:
	uv run celery -A src.infra.queue.celery_app flower --port=5555

# --- Testing ---
test:
	uv run pytest tests/ -v --tb=short

test-unit:
	uv run pytest tests/unit/ -v -m unit

test-integration:
	uv run pytest tests/integration/ -v -m integration

test-e2e:
	uv run pytest tests/e2e/ -v -m e2e

test-ai:
	uv run pytest tests/ai/ -v -m ai

test-cov:
	uv run pytest tests/ --cov=src --cov-report=html --cov-report=term-missing

# --- AI Evals ---
evals:
	uv run python scripts/run_evals.py --threshold 0.85

reindex:
	uv run python scripts/reindex_rag.py

# --- Code Quality ---
lint:
	uv run ruff check src/ tests/

format:
	uv run ruff format src/ tests/
	uv run ruff check --fix src/ tests/

typecheck:
	uv run mypy src/

import-check:
	uv run lint-imports

# --- CI Pipeline ---
ci: lint typecheck test import-check

# --- Docker ---
docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

# --- Install ---
install:
	uv sync

install-dev:
	uv sync --all-groups
