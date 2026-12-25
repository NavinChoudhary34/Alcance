"""Tests for src/alcance/config.py."""

import pytest
from pydantic import ValidationError

from alcance.config import PROJECT_ROOT, Settings, get_settings


def test_defaults(clean_env):
    # _env_file=None makes Settings ignore any real .env file on this machine
    settings = Settings(_env_file=None)

    assert settings.environment == "dev"
    assert settings.log_level == "INFO"
    assert settings.log_format == "console"
    assert settings.random_seed == 42
    assert settings.langsmith_tracing is False
    assert settings.gemini_api_key is None  # secrets are optional until a component needs them


def test_environment_variable_overrides_default(clean_env, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "ci")
    monkeypatch.setenv("RANDOM_SEED", "7")

    settings = Settings(_env_file=None)

    assert settings.environment == "ci"
    assert settings.random_seed == 7  # the text "7" is converted to the integer 7


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("LOG_FORMAT", "xml"),  # only "console" and "json" are allowed
        ("ENVIRONMENT", "staging"),  # only "dev", "ci" and "prod" are allowed
        ("LOG_LEVEL", "LOUD"),  # not a real logging level
        ("RANDOM_SEED", "not-a-number"),  # must be an integer
    ],
)
def test_invalid_values_are_rejected(clean_env, monkeypatch, name, value):
    monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_log_level_is_case_insensitive(clean_env, monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "debug")

    assert Settings(_env_file=None).log_level == "DEBUG"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("true", True), ("false", False), ("1", True), ("0", False)],
)
def test_boolean_flags_are_parsed(clean_env, monkeypatch, raw, expected):
    monkeypatch.setenv("LANGSMITH_TRACING", raw)

    assert Settings(_env_file=None).langsmith_tracing is expected


def test_secrets_are_hidden_when_printed_or_serialised(clean_env, monkeypatch):
    secret = "super-secret-value-123"
    monkeypatch.setenv("GEMINI_API_KEY", secret)
    monkeypatch.setenv("DATABASE_URL", f"postgresql://user:{secret}@host/db")

    settings = Settings(_env_file=None)

    assert secret not in repr(settings)  # what a debugger or traceback shows
    assert secret not in str(settings)  # what print() shows
    assert secret not in settings.model_dump_json()  # what a JSON log line would contain


def test_require_returns_the_secret_value(clean_env, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "abc123")

    assert Settings(_env_file=None).require("gemini_api_key") == "abc123"


def test_require_fails_clearly_when_a_setting_is_missing(clean_env):
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        Settings(_env_file=None).require("gemini_api_key")


def test_data_dir_points_at_the_repository_data_folder(clean_env):
    settings = Settings(_env_file=None)

    assert settings.data_dir == PROJECT_ROOT / "data"
    # Guards against the "one .parent too few" bug: the root must contain pyproject.toml
    assert (PROJECT_ROOT / "pyproject.toml").is_file()


def test_get_settings_returns_the_same_object(clean_env):
    assert get_settings() is get_settings()


def test_cache_clear_picks_up_a_changed_environment(clean_env, monkeypatch):
    first = get_settings()
    monkeypatch.setenv("RANDOM_SEED", "99")

    assert get_settings().random_seed == first.random_seed  # still the cached object

    get_settings.cache_clear()

    assert get_settings().random_seed == 99
