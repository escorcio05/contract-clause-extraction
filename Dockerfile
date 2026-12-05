FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Copy packaging metadata first for Docker layer caching
COPY pyproject.toml LICENSE README.md ./
COPY src ./src
COPY scripts ./scripts

RUN pip install --upgrade pip \
    && pip install --no-cache-dir ".[api]"

# Runtime directories (mounted as volumes in docker-compose; API keys are NEVER baked in)
RUN mkdir -p /app/data /app/cache /app/results /app/logs

ENTRYPOINT ["clausex"]
CMD ["--help"]
