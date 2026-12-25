"""Shared pytest fixtures."""

import logging

import pytest

from alcance.config import Settings, get_settings
from alcance.logging_config import set_run_id


@pytest.fixture(autouse=True)
def reset_settings_cache():
    """Clear the cached settings before and after every test so tests cannot leak."""
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def restore_root_logger():
    """Put the root logger and run id back as they were after every test."""
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    yield
    root.handlers[:] = handlers
    root.setLevel(level)
    set_run_id("-")


@pytest.fixture
def clean_env(monkeypatch):
    """Remove every variable Settings reads, so a developer's shell cannot change results."""
    for field_name in Settings.model_fields:
        monkeypatch.delenv(field_name.upper(), raising=False)
        monkeypatch.delenv(field_name, raising=False)
