# ==============================================================================
# Project Aethelgard: Sovereign Cognitive Twin & Cryptographic Provenance Engine
# Multi-stage Container Build (Python 3.11-slim + uv, non-root runtime)
# ==============================================================================

# ------------------------------------------------------------------------------
# Stage 1: Dependency & Package Builder
# ------------------------------------------------------------------------------
FROM python:3.11-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:0.6.14 /uv /usr/local/bin/uv

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --no-dev --no-install-project

COPY src ./src
RUN uv sync --no-dev --no-editable

# ------------------------------------------------------------------------------
# Stage 2: Minimal Non-Root Production Runtime
# ------------------------------------------------------------------------------
FROM python:3.11-slim-bookworm AS runtime

RUN groupadd --gid 10001 aethelgard \
    && useradd --uid 10001 --gid 10001 --create-home --shell /usr/sbin/nologin aethelgard \
    && mkdir -p /var/lib/aethelgard/data /var/lib/aethelgard/keys /var/lib/aethelgard/watch \
    && chown -R aethelgard:aethelgard /var/lib/aethelgard \
    && chmod 700 /var/lib/aethelgard/keys

COPY --from=builder --chown=aethelgard:aethelgard /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    AETHELGARD_DB=/var/lib/aethelgard/data/ledger.db \
    AETHELGARD_KEY_PATH=/var/lib/aethelgard/keys/ed25519.pem \
    AETHELGARD_FORCE_MOCK_EMBEDDINGS=true \
    OLLAMA_HOST=http://127.0.0.1:11434

USER aethelgard
WORKDIR /var/lib/aethelgard

HEALTHCHECK --interval=15s --timeout=5s --start-period=5s --retries=3 \
  CMD ["twin", "verify"]

CMD ["aethelgard-daemon", "start", "--watch", "/var/lib/aethelgard/watch"]
