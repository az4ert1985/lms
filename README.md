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

## User API

All user endpoints are available under the environment-specific API prefix (for
example, `/api/v1/development/users` or `/api/v1/users` for `production` environment). The API uses the existing `UserService` for
business rules and transaction management.

| Method | Endpoint | Success response |
| --- | --- | --- |
| `POST` | `/users` | `201 Created` with the created user |
| `GET` | `/users` | `200 OK` with a paginated user list |
| `GET` | `/users/{user_id}` | `200 OK` with one user |
| `PATCH` | `/users/{user_id}` | `200 OK` with the updated user |
| `DELETE` | `/users/{user_id}` | `204 No Content` |

List pagination accepts `offset` (minimum `0`, default `0`) and `limit`
(minimum `1`, maximum `100`, default `100`). User creation requires `email`,
`first_name`, and `last_name`. User updates accept any subset of `email`,
`first_name`, `last_name`, and `is_active`.

Domain errors are translated to HTTP responses: a missing user returns `404 Not
Found`, and an email that is already registered returns `409 Conflict`. Invalid
request data and invalid pagination parameters return `422 Unprocessable Entity`.

Interactive API documentation is available at `/docs`; the OpenAPI schema is at
`/openapi.json`.

### Example

```bash
curl -X POST http://127.0.0.1:8000/api/v1/development/users \
  -H 'Content-Type: application/json' \
  -d '{"email":"student@example.com","first_name":"Ivan","last_name":"Petrenko"}'
```
