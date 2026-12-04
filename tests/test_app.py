"""Tests for the home page in every supported language."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


def test_home_page_runs_in_all_languages() -> None:
    for lang in ("fr", "ar", "en"):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "app.py",
            default_timeout=10,
        )
        app.session_state["lang"] = lang
        app.run()
        assert not app.exception


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    monkeypatch.setattr("modules.analysis.bootstrap.ensure_dataset", lambda *args, **kwargs: False)
