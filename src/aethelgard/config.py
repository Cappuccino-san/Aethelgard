"""Fail-fast runtime configuration loader for Project Aethelgard.

Loads environment variables and optional `.env` files using `pydantic-settings`
and validates ledger paths, Ed25519 signing key paths, embedding toggles, and
Ollama endpoints before any subsystem initializes.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from pydantic import Field, ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DATA_DIR = Path.home() / ".local" / "share" / "aethelgard"
DEFAULT_DB_PATH = DEFAULT_DATA_DIR / "ledger.db"
DEFAULT_KEY_PATH = DEFAULT_DATA_DIR / "ed25519.pem"
DEFAULT_OLLAMA_HOST = "http://127.0.0.1:11434"


class ConfigurationError(RuntimeError):
    """Raised when Aethelgard runtime configuration fails validation."""


def _validate_file_path(value: Optional[str], field_name: str, *, allow_memory: bool = False) -> Optional[str]:
    """Validate that an optional path setting is a safe, non-directory file path."""
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        return None
    if "-----BEGIN" in stripped or "\n" in stripped or "\r" in stripped:
        raise ValueError(
            f"{field_name} must be a filesystem path (outside Git and the ledger), "
            "not raw inline key material or multiline text."
        )
    if allow_memory and stripped == ":memory:":
        return ":memory:"

    expanded = Path(stripped).expanduser()
    if expanded.exists() and expanded.is_dir():
        raise ValueError(
            f"{field_name} points to an existing directory ({expanded}); "
            "specify a file path instead."
        )
    parent = expanded.parent
    if parent.exists() and not parent.is_dir():
        raise ValueError(
            f"{field_name} has a non-directory parent path ({parent})."
        )
    return str(expanded)


class AethelgardSettings(BaseSettings):
    """Validated runtime settings for Aethelgard CLI, MCP bridge, and daemon."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    aethelgard_db: Optional[str] = Field(
        default=None,
        alias="AETHELGARD_DB",
        description="Path to SQLite WAL ledger database or ':memory:'.",
    )
    aethelgard_key_path: Optional[str] = Field(
        default=None,
        alias="AETHELGARD_KEY_PATH",
        description="Preferred filesystem path to persistent Ed25519 PEM signing key.",
    )
    aethelgard_signing_key: Optional[str] = Field(
        default=None,
        alias="AETHELGARD_SIGNING_KEY",
        description="Legacy alias for AETHELGARD_KEY_PATH.",
    )
    aethelgard_force_mock_embeddings: bool = Field(
        default=False,
        alias="AETHELGARD_FORCE_MOCK_EMBEDDINGS",
        description="Force deterministic offline BLAKE3 embeddings instead of Ollama.",
    )
    ollama_host: str = Field(
        default=DEFAULT_OLLAMA_HOST,
        alias="OLLAMA_HOST",
        description="HTTP/HTTPS base URL for local Ollama embedding server.",
    )

    @field_validator("aethelgard_db", mode="before")
    @classmethod
    def _validate_db(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("AETHELGARD_DB must be a string path or ':memory:'.")
        return _validate_file_path(value, "AETHELGARD_DB", allow_memory=True)

    @field_validator("aethelgard_key_path", mode="before")
    @classmethod
    def _validate_key_path(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("AETHELGARD_KEY_PATH must be a string file path.")
        return _validate_file_path(value, "AETHELGARD_KEY_PATH")

    @field_validator("aethelgard_signing_key", mode="before")
    @classmethod
    def _validate_signing_key(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("AETHELGARD_SIGNING_KEY must be a string file path.")
        return _validate_file_path(value, "AETHELGARD_SIGNING_KEY")

    @field_validator("ollama_host", mode="before")
    @classmethod
    def _validate_ollama_host(cls, value: Optional[str]) -> str:
        if value is None:
            return DEFAULT_OLLAMA_HOST
        if not isinstance(value, str):
            raise ValueError("OLLAMA_HOST must be a valid HTTP/HTTPS URL string.")
        stripped = value.strip()
        if not stripped:
            return DEFAULT_OLLAMA_HOST
        parsed = urlparse(stripped)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError(
                f"OLLAMA_HOST must be a valid http:// or https:// URL (got '{stripped}')."
            )
        return stripped.rstrip("/")

    @model_validator(mode="after")
    def _validate_key_consistency(self) -> "AethelgardSettings":
        if (
            self.aethelgard_key_path is not None
            and self.aethelgard_signing_key is not None
            and Path(self.aethelgard_key_path).resolve()
            != Path(self.aethelgard_signing_key).resolve()
        ):
            raise ValueError(
                "Conflicting signing key paths: AETHELGARD_KEY_PATH "
                f"({self.aethelgard_key_path}) and AETHELGARD_SIGNING_KEY "
                f"({self.aethelgard_signing_key}) differ. Configure only one."
            )
        return self

    @property
    def resolved_db_path(self) -> Path | str:
        """Return resolved ledger database path (Path or ':memory:')."""
        if self.aethelgard_db == ":memory:":
            return ":memory:"
        if self.aethelgard_db is not None:
            return Path(self.aethelgard_db)
        return DEFAULT_DB_PATH

    @property
    def resolved_key_path(self) -> Path:
        """Return resolved Ed25519 signing key file path."""
        if self.aethelgard_key_path is not None:
            return Path(self.aethelgard_key_path)
        if self.aethelgard_signing_key is not None:
            return Path(self.aethelgard_signing_key)
        return DEFAULT_KEY_PATH


def load_settings(env_file: Optional[Path | str] = ".env") -> AethelgardSettings:
    """Load and validate Aethelgard settings fail-fast from environment and `.env`."""
    try:
        if env_file is None:
            return AethelgardSettings(_env_file=None)  # type: ignore[call-arg]
        return AethelgardSettings(_env_file=str(env_file))  # type: ignore[call-arg]
    except ValidationError as exc:
        details = "; ".join(
            f"{'.'.join(str(loc) for loc in err['loc']) or 'config'}: {err['msg']}"
            for err in exc.errors()
        )
        raise ConfigurationError(
            f"Invalid Aethelgard configuration: {details}. "
            "Check your environment variables or .env file against .env.example."
        ) from exc
