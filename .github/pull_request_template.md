## Summary of Changes

Provide a concise overview of the motivation, changes introduced, and impact on Project Aethelgard.

### Type of Change
- [ ] Bug fix (non-breaking change fixing an issue)
- [ ] New feature (non-breaking change adding functionality)
- [ ] Breaking change (fix or feature affecting existing CLI/MCP/schema behavior)
- [ ] Documentation / Governance / Community standards update
- [ ] CI/CD, Docker, or Developer Experience improvement

---

## Cryptographic & Security Invariants Checklist

- [ ] **Privacy Airlock**: All newly ingested fields still pass through `scrub_payload()` before persistence.
- [ ] **Ledger & Provenance**: BLAKE3 Merkle chaining, RFC 8785 canonical JSON, and Ed25519 signatures remain intact.
- [ ] **Disposable Views**: FTS5, `sqlite-vec`, and KùzuDB views remain cleanly rebuildable via `twin rebuild-views`.
- [ ] **Zero Secrets Committed**: No `.env`, `*.pem`, `*.key`, or real credentials appear in the diff.
- [ ] **Offline Determinism**: Full test suite passes offline with `AETHELGARD_FORCE_MOCK_EMBEDDINGS=true`.

---

## Verification Checklist

| Check | Command | Result |
| :--- | :--- | :--- |
| **Unit & Integration Tests** | `AETHELGARD_FORCE_MOCK_EMBEDDINGS=true uv run pytest -v` | [ ] Pass |
| **Linter (ruff)** | `uvx ruff check src tests` | [ ] Pass |
| **Typecheck (mypy)** | `uv run --no-sync --with mypy mypy src/aethelgard` | [ ] Pass |
| **Package Build** | `uv build` | [ ] Pass |
| **Secret Scan (gitleaks)** | `gitleaks detect --source . --redact` | [ ] Pass |

---

## Related Issues / Tickets

Closes #
