
# LMS API

Learning Management System API based on FastAPI and Python 3.14.

## Requirements

- Python 3.14.0
- uv
- Git
- Fast API
- pydantic
- uvicorn
- Docker (optional)

## Local development

Install dependencies:

```bash
uv sync --all-groups
```

Run API:

```bash
uv run uvicorn app.main:app --reload
```

Open API documentation:

http://127.0.0.1:8000/docs

## Environments

- development
- test
- production

Set APP_ENV to select environment.

## Quality checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run bandit -r app
```

## Tests

```bash
uv run pytest tests/unit --cov=app.config --cov-fail-under=80
uv run pytest tests/integration --cov=app.api --cov-fail-under=80
```

## Docker

```bash
docker compose up --build
```
