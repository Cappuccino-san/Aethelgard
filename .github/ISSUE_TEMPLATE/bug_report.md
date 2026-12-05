---
name: Bug Report
about: Report a bug, cryptographic verification defect, or retrieval discrepancy
title: "[BUG]: "
labels: ["bug"]
assignees: ""
---

### Component Affected
- [ ] Privacy Airlock (`src/aethelgard/airlock.py`)
- [ ] Cryptographic Ledger / Canonical JSON (`ledger.py`, `canonical.py`)
- [ ] Disposable Views (`views.py`, `embeddings.py`, `graph.py`)
- [ ] 3-Way Hybrid RRF Ranker (`ranker.py`)
- [ ] FastMCP Stdio Bridge (`mcp.py`, `server.py`)
- [ ] Passive Capture (`git_hook.py`, `listener.py`, `daemon.py`, `systemd.py`)
- [ ] Local Read-Only Web Viewer (`viewer.py`)
- [ ] CLI, Configuration, or Docker (`cli.py`, `config.py`, `Dockerfile`)

### Describe the Bug
A clear and concise description of what went wrong. Please do **not** paste real API keys, private keys, or sensitive personal payloads.

### Steps to Reproduce
1. Run command `...` or invoke MCP tool `...`
2. Observe output `...`
3. See error or unexpected behavior `...`

### Expected Behavior
A clear description of what you expected to happen.

### Environment Details
- **OS**: [e.g. Ubuntu 24.04, macOS 15, Windows 11 / WSL2]
- **Python Version**: [e.g. 3.11 / 3.12]
- **Embedding Mode**: [e.g. Ollama `nomic-embed-text` / `AETHELGARD_FORCE_MOCK_EMBEDDINGS=true`]
- **Install Method**: [e.g. `uv sync`, `pip`, Docker Compose]

### Additional Context
Add redacted logs, stack traces, or minimal reproduction fixtures here.
