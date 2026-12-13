FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/Shaileshchaskar81/explore-azure2027"
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY agents ./agents
COPY api ./api
COPY observability ./observability
COPY tools ./tools
RUN useradd --system --uid 10001 app
USER app
ENV PATH="/srv/.venv/bin:$PATH" PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
