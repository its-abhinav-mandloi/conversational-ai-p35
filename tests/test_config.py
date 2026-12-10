"""Configuration overrides must work for both Python callers and the environment."""

import pytest
from pydantic import ValidationError

from agri_navigator.config import Settings


def test_python_settings_override_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("AGRI_SQLITE_PATH", str(tmp_path / "environment.db"))
    monkeypatch.setenv("AGRI_TOP_K", "7")
    settings = Settings(_env_file=None, sqlite_path=tmp_path / "explicit.db", top_k=2)
    assert settings.sqlite_path == tmp_path / "explicit.db"
    assert settings.top_k == 2


def test_environment_aliases_still_work(monkeypatch, tmp_path):
    monkeypatch.setenv("AGRI_SQLITE_PATH", str(tmp_path / "environment.db"))
    monkeypatch.setenv("AGRI_TOP_K", "7")
    settings = Settings(_env_file=None)
    assert settings.sqlite_path == tmp_path / "environment.db"
    assert settings.top_k == 7


@pytest.mark.parametrize(
    "overrides",
    [{"top_k": 0}, {"max_history_turns": 0}, {"min_similarity": 1.1}, {"llm_mode": "invalid"}],
)
def test_invalid_python_settings_are_rejected(overrides):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **overrides)
