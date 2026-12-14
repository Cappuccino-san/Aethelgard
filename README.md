# Project Aethelgard: Sovereign Cognitive Twin & Cryptographic Provenance Engine

[![CI](https://github.com/Cappuccino-san/Aethelgard/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Cappuccino-san/Aethelgard/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Cappuccino-san/Aethelgard)](https://github.com/Cappuccino-san/Aethelgard/releases)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Provenance: BLAKE3 + Ed25519](https://img.shields.io/badge/Provenance-BLAKE3_%2B_Ed25519-0A3A60.svg)](#system-architecture)
[![SQLite WAL + FTS5](https://img.shields.io/badge/SQLite-WAL_%2B_FTS5_%2B_sqlite--vec-003B57.svg?logo=sqlite&logoColor=white)](#system-architecture)
[![MCP: FastMCP stdio](https://img.shields.io/badge/MCP-FastMCP_stdio-6B4FBB.svg)](#3-quick-mcp-integration)

**Project Aethelgard** (`v1.0.0`) is a local-first, offline-capable cognitive provenance engine and Model Context Protocol (MCP) memory layer. Foundation models commoditize and rotate; your engineering context—the architectural decisions you made, the alternatives you rejected, the commits you shipped, and the execution outcomes you verified—compounds.

Aethelgard captures that context into a single tamper-evident **SQLite WAL** ledger chained with **BLAKE3** hashes and signed with a persistent host **Ed25519** key, scrubs secrets at ingress via a **Privacy Airlock**, projects three decoupled disposable materialized views (**SQLite FTS5**, **sqlite-vec**, and **KùzuDB**), and exposes 3-way hybrid **Reciprocal Rank Fusion (RRF)** retrieval to any IDE or autonomous agent over **FastMCP stdio**.

---

## Quickstart

### 1. Local Setup & Offline Test Suite (`uv`)

Aethelgard requires **Python >= 3.11** and runs 100% offline with deterministic mock embeddings when `AETHELGARD_FORCE_MOCK_EMBEDDINGS=true` is set.

```bash
# Clone the repository
git clone https://github.com/Cappuccino-san/Aethelgard.git
cd Aethelgard

# Bootstrap local environment variables (never commit .env)
cp .env.example .env

# Install runtime and development dependencies
uv sync --dev

# Run the full 50-test deterministic offline suite
AETHELGARD_FORCE_MOCK_EMBEDDINGS=true uv run pytest -v
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
$env:AETHELGARD_FORCE_MOCK_EMBEDDINGS = "true"
uv run pytest -v
```

### 2. Core CLI (`twin`)

```bash
# Commit a signed Architectural Decision Record (ADR)
uv run twin commit \
  --title "Use SQLite WAL for Event Ledger" \
  --context "Local durability and zero-cloud sovereignty" \
  --rejected "Cloud-only vector SaaS" "Plain markdown notes" \
  --decision "SQLite 3 in WAL mode storing RFC 8785 canonical JSON"

# Append an engineering note
uv run twin note "Verified BLAKE3 Merkle chain and Ed25519 signature invariants"

# Execute 3-way hybrid RRF recall (BM25 + Vector + Graph)
uv run twin search "why do we use SQLite WAL?"

# Drop and rebuild all disposable materialized views from the immutable ledger
uv run twin rebuild-views

# Verify the complete BLAKE3 Merkle chain and Ed25519 signatures from Genesis
uv run twin verify

# Launch the local read-only web viewer (strictly bound to 127.0.0.1)
uv run twin viewer --port 8080
```

### 3. Quick MCP Integration

Aethelgard exposes 5 canonical tools over standard I/O (`stdio`): `recall_context`, `commit_decision`, `trace_entity_history`, `log_execution_artifact`, and `verify_provenance`.

```bash
# Run the FastMCP stdio server directly
uv run twin mcp
# or
uv run aethelgard-mcp
```

Example `.agents/mcp_config.json` entry:

```json
{
  "mcpServers": {
    "aethelgard": {
      "command": "uv",
      "args": ["run", "twin", "mcp"]
    }
  }
}
```

---

## Environment Variables & Configuration

Aethelgard validates all runtime configuration fail-fast on startup using [`pydantic-settings`](src/aethelgard/config.py) (`AethelgardSettings`), reading from the process environment and an optional root `.env` file. Malformed URLs, directory paths passed as files, inline private key strings, or conflicting signing key paths fail immediately with exit code `2` before initializing storage.

```bash
# Create your local override file from the tracked template
cp .env.example .env
```

| Variable | Required | Default | Description |
| :--- | :---: | :--- | :--- |
| `AETHELGARD_DB` | No | `~/.local/share/aethelgard/ledger.db` | Path to the immutable SQLite WAL ledger database (or `:memory:` for ephemeral testing). |
| `AETHELGARD_KEY_PATH` | No | `~/.local/share/aethelgard/ed25519.pem` | Preferred filesystem path to the persistent Ed25519 signing key PEM file (auto-generated with `0600` permissions outside Git/ledger if absent). |
| `AETHELGARD_SIGNING_KEY` | No | *(unset)* | Legacy alias for `AETHELGARD_KEY_PATH` (must be a filesystem path, never inline PEM material; do not set to a different path than `AETHELGARD_KEY_PATH`). |
| `AETHELGARD_FORCE_MOCK_EMBEDDINGS` | No | `false` | When `true`/`1`, forces deterministic offline 768d BLAKE3 token embeddings instead of calling Ollama (recommended for CI and air-gapped hosts). |
| `OLLAMA_HOST` | No | `http://127.0.0.1:11434` | HTTP/HTTPS base URL for the local Ollama inference server hosting `nomic-embed-text`. |

> **Security Note:** `.env`, `*.pem`, `*.key`, and local SQLite/KùzuDB artifacts are strictly excluded in [`.gitignore`](.gitignore) and [`.dockerignore`](.dockerignore). Never commit `.env` or signing keys to version control.

---

## Docker Quickstart

Aethelgard ships with a multi-stage `python:3.11-slim-bookworm` + `uv` [`Dockerfile`](Dockerfile) running as a dedicated non-root user (`aethelgard`, UID `10001`), strict [`.dockerignore`](.dockerignore) secret isolation, and a [`docker-compose.yml`](docker-compose.yml) stack with persistent ledger and key volumes.

```bash
# 1. Optional: create a local .env file (safe defaults are injected if omitted)
cp .env.example .env

# 2. Build and launch the Aethelgard service in detached mode (offline mock embeddings by default)
docker compose up --build -d

# 3. Verify container healthcheck (runs `twin verify` against the mounted ledger volume)
docker inspect --format='{{.State.Health.Status}}' aethelgard-engine
docker compose exec aethelgard twin verify

# 4. Run interactive CLI or FastMCP stdio sessions against the same persistent volumes
docker compose exec aethelgard twin note "Containerized provenance check"
docker compose run --rm -i aethelgard twin mcp

# 5. Optional: launch with a local Ollama sidecar for live `nomic-embed-text` embeddings
OLLAMA_HOST=http://ollama:11434 AETHELGARD_FORCE_MOCK_EMBEDDINGS=false \
  docker compose --profile ollama up --build -d

# 6. Tear down containers (add `-v` to wipe persistent volumes)
docker compose down
```

> **`.env` Injection Note:** `docker-compose.yml` loads `.env` at runtime (`required: false`) and never bakes `.env`, local databases, or Ed25519 keys into image layers. Persistent data is separated into two named volumes: `aethelgard_data` (`/var/lib/aethelgard/data`) and `aethelgard_keys` (`/var/lib/aethelgard/keys`, mode `0700`).

---

## System Architecture

```mermaid
%%{init: {'flowchart': {'htmlLabels': false}}}%%
flowchart TD
    subgraph Clients["Clients & Ingestion Sources"]
        CLI["twin CLI"]
        Agent["Autonomous Agent / IDE"]
        GitHook["Git Post-Commit Hook"]
        Daemon["Watchdog Daemon (PassiveFSListener)"]
    end

    subgraph Config["Startup Validation"]
        Settings["Pydantic BaseSettings (config.py)"]
    end

    subgraph MCPLayer["FastMCP Server Bridge (5 Canonical Tools)"]
        direction TB
        MCP_Recall["recall_context"]
        MCP_Commit["commit_decision"]
        MCP_Trace["trace_entity_history"]
        MCP_Log["log_execution_artifact"]
        MCP_Verify["verify_provenance"]
    end

    subgraph Security["Privacy & Cryptographic Invariants"]
        Airlock["Privacy Airlock (scrub_payload & Shannon entropy)"]
        KeyStore["Persistent Ed25519 Key (ed25519.pem outside Git)"]
    end

    subgraph Storage["Immutable Storage Layer"]
        Ledger["SQLite WAL Ledger (ledger.db) - RFC 8785 JSON, BLAKE3 Merkle Chain, Ed25519"]
    end

    subgraph Views["Disposable Materialized Views (Rebuildable)"]
        FTS5["Lexical View (SQLite FTS5 BM25)"]
        VecView["Semantic View (sqlite-vec 768d / Ollama or Mock)"]
        Kuzu["Episodic Graph View (KuzuDB Property Graph)"]
    end

    subgraph Retrieval["3-Way Hybrid Retrieval"]
        RRF["Hybrid RRF Ranker (BM25 + Vec + Graph, Psi weighting, Time Decay)"]
    end

    Settings --> CLI
    Settings --> MCPLayer
    Settings --> Daemon

    Agent -->|JSON-RPC stdio| MCPLayer
    CLI -->|Commands| Airlock
    CLI -->|twin search| RRF
    CLI -->|twin verify| Ledger

    GitHook -->|Filtered commit metadata| Airlock
    Daemon -->|Debounced file changes| Airlock
    MCP_Commit -->|Decision payload| Airlock
    MCP_Log -->|Execution artifact| Airlock

    Airlock -->|Canonical scrubbed payload| Ledger
    KeyStore -->|Ed25519 Signing Key| Ledger

    Ledger -.->|Sync & Rebuild| FTS5
    Ledger -.->|Sync & Rebuild| VecView
    Ledger -.->|Sync & Rebuild| Kuzu

    FTS5 -->|Lexical Ranks| RRF
    VecView -->|Cosine Similarity Ranks| RRF
    Kuzu -->|Topology & Lineage| RRF
    MCP_Recall -->|3-Way Hybrid Query| RRF
    MCP_Trace -->|Graph Traversal| Kuzu
    MCP_Verify -->|Merkle & Sig Audit| Ledger
```

### Architectural Subsystems

1. **Model Context Protocol (MCP) Bridge (`mcp.py`, `server.py`)**:
   - Exposes 5 canonical tools over `stdio`: `recall_context`, `commit_decision`, `trace_entity_history`, `log_execution_artifact`, and `verify_provenance`.
2. **Privacy Airlock & Cryptographic Ledger (`airlock.py`, `canonical.py`, `ledger.py`)**:
   - **Privacy Airlock**: Intercepts raw payloads pre-persistence, redacting regex-matched credentials (`sk-...`, `AKIA...`, GitHub/Slack tokens, PEM blocks) and high-entropy secret tokens via Shannon entropy gating.
   - **RFC 8785 Canonical JSON**: Deterministic payload serialization before hashing.
   - **BLAKE3 Merkle Chain & Ed25519 Signatures**: Every event forms a continuous cryptographic chain:
     $$H_n = \text{BLAKE3}(H_{n-1} \parallel \text{Payload}_n)$$
     signed by a persistent host Ed25519 key stored outside Git and the ledger.
3. **Decoupled Disposable Materialized Views (`views.py`, `embeddings.py`, `graph.py`)**:
   - **Lexical View (SQLite FTS5)**: Exact BM25 ranking over identifiers, code tokens, and error messages.
   - **Semantic View (`sqlite-vec`)**: 768-dimensional dense vectors via Ollama (`nomic-embed-text`) with transparent deterministic BLAKE3 offline fallback.
   - **Episodic Graph View (KùzuDB)**: Property graph modeling `Decision`, `Event`, and `Entity` nodes linked by `SUPERSEDES`, `CAUSED`, and `INVOLVES` edges.
4. **3-Way Hybrid Reciprocal Rank Fusion (`ranker.py`)**:
   - Fuses lexical, vector, and graph rankings while filtering superseded decisions by default ($\Psi_{\text{superseded}} = 0.0, \Psi_{\text{active}} = 1.0$) and applying optional half-life exponential time decay:
     $$\text{RRF}(d) = \sum_{c \in \{\text{BM25}, \text{Vec}, \text{Graph}\}} \frac{w_c}{k + r_c(d)} \cdot \Psi(d) \cdot e^{-\lambda \Delta t}$$
5. **Passive Capture & Local Read-Only Viewer (`git_hook.py`, `listener.py`, `daemon.py`, `viewer.py`)**:
   - Non-blocking Git `post-commit` hook (`exit 0` guaranteed under all error conditions), Watchdog filesystem daemon with lockfile/build-artifact filtering, systemd user unit generator, and a strictly `127.0.0.1`-bound read-only web viewer.

---

## Engineering Differentiation & Invariants

| Design Invariant | How Aethelgard Enforces It |
| :--- | :--- |
| **Vendor-Neutral Memory** | Local SQLite + FastMCP stdio bridge decouples long-term engineering memory from any single LLM provider or chat session. |
| **Disposable Views (`INV-01`)** | `ledger.db` is the sole source of truth; FTS5, `sqlite-vec`, and KùzuDB can be dropped and reconstructed deterministically via `twin rebuild-views`. |
| **Tamper-Evident Provenance** | Middle edits or row deletions break BLAKE3 hash chaining and Ed25519 signature verification (`twin verify`). *(Honest scope: tamper-evident against silent corruption/edits, not tamper-proof against an adversary controlling both host ledger and private key—keep backups offline.)* |
| **Zero-Friction Passive Capture** | Non-blocking Git hooks (`aethelgard-hook`) and debounced Watchdog listeners (`aethelgard-daemon`) capture engineering provenance without interrupting commits. |
| **Fail-Fast & Air-Gapped CI** | Pydantic settings validation (`config.py`), deterministic mock embeddings, full-history Gitleaks scanning, and multi-stage non-root Docker builds ensure reproducible local/CI parity. |

---

## Repository Layout

- `src/aethelgard/config.py` — Fail-fast `pydantic-settings` configuration loader and validator
- `src/aethelgard/airlock.py` — Privacy Airlock regex & Shannon entropy secret scrubber
- `src/aethelgard/canonical.py` — RFC 8785 canonical JSON serializer
- `src/aethelgard/ledger.py` — SQLite WAL ledger, BLAKE3 Merkle chain, persistent Ed25519 signing
- `src/aethelgard/views.py` — Decoupled FTS5 and `sqlite-vec` materialized views
- `src/aethelgard/embeddings.py` — Ollama `nomic-embed-text` client with deterministic offline fallback
- `src/aethelgard/graph.py` — KùzuDB embedded property graph view
- `src/aethelgard/ranker.py` — 3-way hybrid Reciprocal Rank Fusion (RRF) engine
- `src/aethelgard/mcp.py` & `server.py` — FastMCP stdio bridge exposing 5 canonical tools
- `src/aethelgard/filters.py` — Lockfile, artifact, and virtualenv path filter
- `src/aethelgard/git_hook.py` — Non-blocking Git post-commit hook ingestion
- `src/aethelgard/listener.py` & `daemon.py` — Watchdog filesystem listener & passive capture daemon
- `src/aethelgard/systemd.py` — Linux/WSL2 systemd user service unit generator
- `src/aethelgard/viewer.py` — Local `127.0.0.1` read-only web viewer
- `src/aethelgard/cli.py` — Unified `twin` CLI entrypoint
- `tests/` — 50 offline unit & integration tests across all subsystems

---

## Governance, Licensing & Standards

Project Aethelgard is open-source software governed by the following repository standards:

- [LICENSE](LICENSE): MIT License — Copyright (c) 2026 Project Aethelgard (Cappuccino-san).
- [SECURITY.md](SECURITY.md): Vulnerability reporting policy, cryptographic threat model, and coordinated disclosure SLAs.
- [CONTRIBUTING.md](CONTRIBUTING.md): Developer prerequisites, lint/typecheck/test commands, invariants, and PR workflow.
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md): Contributor Covenant v2.1.
- [Issue Templates](.github/ISSUE_TEMPLATE/): Structured [bug report](.github/ISSUE_TEMPLATE/bug_report.md) and [feature request](.github/ISSUE_TEMPLATE/feature_request.md) templates.
- [Pull Request Template](.github/pull_request_template.md): Cryptographic invariants and CI verification checklist.

---

## Latest Release Highlights (`v0.1.0`)

- **Tamper-Evident Provenance Ledger**: SQLite WAL event log with BLAKE3 Merkle chaining, RFC 8785 canonical JSON, and persistent Ed25519 signatures.
- **Privacy Airlock**: Ingress secret scrubbing (`scrub_payload()`) before persistence.
- **3-Way Hybrid RRF Retrieval**: Disposable materialized views across SQLite FTS5, `sqlite-vec`, and KùzuDB, rebuildable via `twin rebuild-views`.
- **FastMCP stdio Server**: Exposes `recall_context`, `commit_decision`, `trace_entity_history`, `log_execution_artifact`, and `verify_provenance`.
- **Deterministic Offline Suite**: 50-test `pytest` suite passing offline with `AETHELGARD_FORCE_MOCK_EMBEDDINGS=true`.

## Roadmap

- [ ] Enable `main` branch protection rules requiring passing `CI/CD Pipeline` status checks and PR reviews.
- [ ] Add automated release artifact signing and SBOM generation in GitHub Actions.
- [ ] Expand KùzuDB graph traversal queries for multi-hop architectural decision lineage.
