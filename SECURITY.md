# Security Policy & Vulnerability Reporting

## Cryptographic Provenance & Local-First Threat Model

**Project Aethelgard** is a local-first cognitive provenance ledger combining a Privacy Airlock secret scrubber, RFC 8785 canonical JSON serialization, a BLAKE3 Merkle hash chain, persistent Ed25519 event signing, and a loopback-restricted read-only web viewer.

Because Aethelgard ingests developer decisions, commits, and execution artifacts:
- **Tamper-Evidence Integrity**: Any defect that breaks BLAKE3 hash chaining, Ed25519 signature verification, or RFC 8785 canonicalization is treated as a **High/Critical Security Defect**.
- **Privacy Airlock Bypass**: Any regression allowing API keys, private keys, or high-entropy secrets to bypass `scrub_payload` prior to persistence is treated as a **High Security Defect**.
- **Loopback Isolation**: The local viewer (`aethelgard.viewer`) is strictly bound to `127.0.0.1` and strictly read-only (`GET` only); any bind-bypass or write-side exposure is treated as a **Critical Security Defect**.
- **Honest Scope**: Aethelgard is *tamper-evident*, not *tamper-proof* against an adversary with write access to both the SQLite ledger and the Ed25519 signing key on the same host. Always keep `ed25519.pem` outside Git repositories and maintain offline ledger backups.

---

## Supported Versions

Only active release lines receive security fixes and patches:

| Version | Supported          | Severity Classes Accepted |
| ------- | ------------------ | ------------------------- |
| 1.0.x   | :white_check_mark: | Critical, High, Medium    |
| < 1.0   | :x:                | None (End of Life)        |

---

## Reporting a Vulnerability

If you discover a security vulnerability, please **do not open a public GitHub issue**. Use private coordinated disclosure so a fix can be verified and released safely.

### Coordinated Disclosure Procedure

1. **Private Advisory**: Report via [GitHub Private Vulnerability Reporting](https://github.com/Cappuccino-san/Aethelgard/security/advisories/new) on the `Cappuccino-san/Aethelgard` repository.
2. **Required Information in Report**:
   - **Component Affected**: (e.g., `airlock.py`, `ledger.py`, `canonical.py`, `mcp.py`, `viewer.py`, `config.py`, `git_hook.py`, `daemon.py`)
   - **Vulnerability Class**:
     - *Cryptographic / Provenance Bypass*: Merkle chain validation bypass, Ed25519 verification flaw, canonicalization collision.
     - *Secret Leakage / Airlock Bypass*: Unredacted credentials or `.env`/key ingestion into ledger or container layers.
     - *Injection / Traversal*: SQLite FTS5/Cypher (KùzuDB) query injection, XSS in local viewer HTML, path traversal.
     - *Network / Binding Violation*: Non-loopback binding of the read-only viewer or unsafe MCP transport exposure.
   - **Reproduction Steps**: Minimal test case, payload, or CLI invocation demonstrating the issue offline.
   - **Suggested Remediation**: Optional patch or mitigation strategy.
3. **Response SLAs**:
   - **Initial Acknowledgement**: Within 24 hours.
   - **Triage & Severity Assessment**: Within 48 hours.
   - **Remediation & Patch Release**: Within 7 business days for Critical or High vulnerabilities.
4. **Public Disclosure**:
   - Coordinated disclosure occurs after a patched release is published, with researcher attribution unless anonymity is requested.

---

## Secure Engineering Practices

- **Zero Secrets in Repository**: Automated full-history Gitleaks scanning runs in CI on every push and pull request, backed by local `.pre-commit-config.yaml` hooks.
- **External Key Storage**: Ed25519 keys are stored outside Git and outside `ledger.db` with `0600` file permissions where supported by the OS.
- **Fail-Fast Configuration**: Startup settings validation (`aethelgard.config`) rejects inline PEM strings, directory paths, and malformed URLs before initializing storage.
- **Air-Gapped Testability**: The full test suite runs deterministically offline (`AETHELGARD_FORCE_MOCK_EMBEDDINGS=true`) with zero live cloud credentials.
