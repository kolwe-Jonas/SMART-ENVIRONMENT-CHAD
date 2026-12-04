"""Offline AppTest smoke tests for the dashboard languages."""
from pathlib import Path

import pandas as pd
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


def test_dashboard_honors_preselected_theme(monkeypatch):
    rows = [
        ("hygiene_basic", location, year, 20.0 + 0.5 * (year - 2004) + offset)
        for location, offset in (("national", 0.0), ("urban", 5.0), ("rural", -3.0))
        for year in range(2004, 2025)
    ]
    frame = pd.DataFrame(rows, columns=["indicator", "location", "year", "value"])
    monkeypatch.setattr("modules.ui.data.get_observations", lambda lang, stop_on_error=True: frame)
    script_path = Path(__file__).resolve().parents[1] / "pages" / "1_dashboard.py"
    at = AppTest.from_file(script_path, default_timeout=20)
    at.session_state["lang"] = "fr"
    at.session_state["dashboard_theme"] = "hygiene"
    at.run()
    assert not at.exception
    assert at.radio[0].value == "hygiene"
