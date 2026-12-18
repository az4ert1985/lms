FROM ghcr.io/astral-sh/uv:0.9.18 AS uv
FROM python:3.14-slim AS runtime
COPY --from=uv /uv /uvx /bin/
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1
WORKDIR /app
# Install dependencies using the lockfile
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev
# Copy application
COPY app ./app
# Run as non-root user
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
