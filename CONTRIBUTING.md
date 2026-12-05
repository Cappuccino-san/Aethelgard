# Contributing to Project Aethelgard

Thank you for your interest in contributing to **Project Aethelgard**! Aethelgard is a local-first Sovereign Cognitive Twin and Cryptographic Provenance Engine built in Python with SQLite WAL, BLAKE3, Ed25519, `sqlite-vec`, KùzuDB, and FastMCP.

---

## Code of Conduct

All contributors are expected to uphold the [Contributor Covenant v2.1](CODE_OF_CONDUCT.md).

---

## Local Development Setup

### Prerequisites

- **Python**: >= 3.11 (managed with [`uv`](https://github.com/astral-sh/uv))
- **Git**: >= 2.30
- **Ollama** *(optional)*: Local `nomic-embed-text` model for live 768-dimensional embeddings (tests run 100% offline using deterministic mock embeddings)
- **Docker & Docker Compose** *(optional)*: For containerized execution and smoke testing

### Quick Environment Setup

```bash
git clone https://github.com/Cappuccino-san/Aethelgard.git
cd Aethelgard

# Copy environment template (never commit .env!)
cp .env.example .env

# Install runtime and dev dependencies via uv
uv sync --dev

# Optional: install local pre-commit secret-scanning hooks
pip install pre-commit && pre-commit install
```

---

## Building, Linting, Typechecking & Testing

All tests are strictly deterministic and run 100% offline when `AETHELGARD_FORCE_MOCK_EMBEDDINGS=true` is set.

```bash
# Run full unit & integration test suite offline
AETHELGARD_FORCE_MOCK_EMBEDDINGS=true uv run pytest -v

# Run Python linter (ruff)
uvx ruff check src tests

# Run static typecheck (mypy)
uv run --no-sync --with mypy mypy src/aethelgard

# Build sdist and wheel artifacts
uv build

# Verify CLI entry points
uv run twin --help
uv run aethelgard-mcp --help
uv run aethelgard-daemon --help
uv run aethelgard-hook --help
```

On Windows PowerShell:

```powershell
$env:AETHELGARD_FORCE_MOCK_EMBEDDINGS = "true"
uv run pytest -v
```

---

## Engineering Standards & Invariants

1. **Privacy Airlock First**: Every ingested event must pass through `scrub_payload()` before RFC 8785 canonicalization and persistence. Never bypass the Airlock.
2. **Immutable Ledger / Disposable Views**: `ledger.db` is the single cryptographic source of truth. FTS5, `sqlite-vec`, and KùzuDB views must remain 100% drop-and-rebuildable via `twin rebuild-views`.
3. **Non-Blocking Git Hooks**: Post-commit hooks must strictly exit `0` under all failure modes so developer git workflows are never interrupted.
4. **Loopback-Only Read-Only Viewer**: `aethelgard.viewer` must remain bound strictly to `127.0.0.1` and reject non-`GET` methods.
5. **Offline Determinism**: New tests must never require live external network calls, live Ollama instances, or real API tokens.
6. **Zero Secret Leaks**: Never commit `.env`, `*.pem`, `*.key`, or real credentials. All `.env.example` entries must remain safe dummy defaults.

---

## Pull Request Guidelines

1. **Branch Naming**:
   - `feat/<description>` for new features or MCP tools
   - `fix/<description>` for bug or cryptographic/retrieval fixes
   - `chore/<description>` for CI, Docker, dependency, or documentation updates
2. **Commit Messages**:
   - Follow [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `chore:`, `docs:`, `test:`, `refactor:`.
3. **Verification**:
   - Confirm `pytest`, `ruff`, `mypy`, and `uv build` pass cleanly before requesting review.
   - Complete the checklist in [`.github/pull_request_template.md`](.github/pull_request_template.md).
