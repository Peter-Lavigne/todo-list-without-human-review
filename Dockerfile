FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY README.md LICENSE ./
COPY src/ ./src/
RUN uv sync --frozen

EXPOSE 8080

CMD ["uv", "run", "todo-server"]
