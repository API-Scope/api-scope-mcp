FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY pyproject.toml README.md LICENSE api_scope_mcp.py ./
RUN pip install . && useradd --create-home --uid 10001 mcpuser

USER mcpuser
ENTRYPOINT ["api-scope-mcp"]
