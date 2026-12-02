"""Offline AppTest smoke tests for the dashboard languages."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    monkeypatch.setattr("modules.analysis.bootstrap.ensure_dataset", lambda *args, **kwargs: False)


def test_dashboard_runs_in_all_languages() -> None:
    script_path = Path(__file__).resolve().parents[1] / "pages" / "1_dashboard.py"
    for lang in ("fr", "ar", "en"):
        app = AppTest.from_file(script_path, default_timeout=20)
        app.session_state["lang"] = lang
        app.run()
        assert not app.exception


def test_dashboard_projection_runs() -> None:
    script_path = Path(__file__).resolve().parents[1] / "pages" / "1_dashboard.py"
    app = AppTest.from_file(script_path, default_timeout=20)
    app.session_state["lang"] = "fr"
    app.session_state["proj_water_basic"] = True
    app.session_state["proj_water_safe"] = True
    app.run()
    assert not app.exception
