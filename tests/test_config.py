"""Unit tests for fail-fast Pydantic runtime configuration (config.py)."""

from pathlib import Path

import pytest

from aethelgard.cli import main as cli_main
from aethelgard.config import (
    DEFAULT_DB_PATH,
    DEFAULT_KEY_PATH,
    DEFAULT_OLLAMA_HOST,
    ConfigurationError,
    load_settings,
)


def _clear_aethelgard_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "AETHELGARD_DB",
        "AETHELGARD_KEY_PATH",
        "AETHELGARD_SIGNING_KEY",
        "AETHELGARD_FORCE_MOCK_EMBEDDINGS",
        "OLLAMA_HOST",
    ):
        monkeypatch.delenv(var, raising=False)


def test_default_settings_resolve_safely(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _clear_aethelgard_env(monkeypatch)
    monkeypatch.chdir(tmp_path)

    settings = load_settings(env_file=None)
    assert settings.resolved_db_path == DEFAULT_DB_PATH
    assert settings.resolved_key_path == DEFAULT_KEY_PATH
    assert settings.aethelgard_force_mock_embeddings is False
    assert settings.ollama_host == DEFAULT_OLLAMA_HOST


def test_settings_load_from_dotenv_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _clear_aethelgard_env(monkeypatch)
    db_file = tmp_path / "custom.db"
    key_file = tmp_path / "custom.pem"
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"AETHELGARD_DB={db_file}\n"
        f"AETHELGARD_KEY_PATH={key_file}\n"
        "AETHELGARD_SIGNING_KEY=\n"
        "AETHELGARD_FORCE_MOCK_EMBEDDINGS=true\n"
        "OLLAMA_HOST=http://ollama:11434/\n",
        encoding="utf-8",
    )

    settings = load_settings(env_file=env_file)
    assert settings.resolved_db_path == db_file
    assert settings.resolved_key_path == key_file
    assert settings.aethelgard_force_mock_embeddings is True
    assert settings.ollama_host == "http://ollama:11434"


def test_settings_accepts_legacy_signing_key_alias(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _clear_aethelgard_env(monkeypatch)
    legacy_key = tmp_path / "legacy.pem"
    monkeypatch.setenv("AETHELGARD_SIGNING_KEY", str(legacy_key))

    settings = load_settings(env_file=None)
    assert settings.resolved_key_path == legacy_key


def test_settings_rejects_conflicting_key_paths(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _clear_aethelgard_env(monkeypatch)
    monkeypatch.setenv("AETHELGARD_KEY_PATH", str(tmp_path / "a.pem"))
    monkeypatch.setenv("AETHELGARD_SIGNING_KEY", str(tmp_path / "b.pem"))

    with pytest.raises(ConfigurationError, match="Conflicting signing key paths"):
        load_settings(env_file=None)


def test_settings_rejects_directory_as_db_or_key_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _clear_aethelgard_env(monkeypatch)
    monkeypatch.setenv("AETHELGARD_DB", str(tmp_path))

    with pytest.raises(ConfigurationError, match="existing directory"):
        load_settings(env_file=None)

    _clear_aethelgard_env(monkeypatch)
    monkeypatch.setenv("AETHELGARD_KEY_PATH", str(tmp_path))
    with pytest.raises(ConfigurationError, match="existing directory"):
        load_settings(env_file=None)


def test_settings_rejects_inline_pem_material(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_aethelgard_env(monkeypatch)
    fake_pem_marker = "-----BEGIN " + "ED25519 KEY-----"
    monkeypatch.setenv("AETHELGARD_SIGNING_KEY", fake_pem_marker)

    with pytest.raises(ConfigurationError, match="filesystem path"):
        load_settings(env_file=None)


def test_settings_rejects_invalid_ollama_host(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_aethelgard_env(monkeypatch)
    monkeypatch.setenv("OLLAMA_HOST", "not-a-valid-url")

    with pytest.raises(ConfigurationError, match="OLLAMA_HOST"):
        load_settings(env_file=None)


def test_settings_rejects_invalid_boolean(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_aethelgard_env(monkeypatch)
    monkeypatch.setenv("AETHELGARD_FORCE_MOCK_EMBEDDINGS", "definitely-not-bool")

    with pytest.raises(ConfigurationError, match="AETHELGARD_FORCE_MOCK_EMBEDDINGS"):
        load_settings(env_file=None)


def test_cli_fails_fast_on_invalid_config(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _clear_aethelgard_env(monkeypatch)
    monkeypatch.setenv("OLLAMA_HOST", "ftp://invalid-scheme")

    rc = cli_main(["verify"])
    captured = capsys.readouterr()
    assert rc == 2
    assert "Invalid Aethelgard configuration" in captured.err
