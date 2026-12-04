"""The import page renders in every language when no file is uploaded."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PAGE = str(Path(__file__).resolve().parent.parent / "pages" / "2_import.py")


@pytest.fixture(autouse=True)
def _logged_in(monkeypatch):
    monkeypatch.setattr("modules.ui.auth.is_logged_in", lambda: True)


@pytest.mark.parametrize("lang", ["fr", "ar", "en"])
def test_page_renders_without_file(lang):
    at = AppTest.from_file(PAGE, default_timeout=20)
    at.session_state["lang"] = lang
    at.run()
    assert not at.exception


def test_page_is_closed_when_auth_is_not_configured(monkeypatch):
    monkeypatch.setattr("modules.ui.auth.is_logged_in", lambda: False)
    monkeypatch.setattr("modules.ui.auth.configured_providers", lambda: [])
    at = AppTest.from_file(PAGE, default_timeout=20)
    at.run()
    assert not at.exception
    assert len(at.warning) >= 1
    assert len(at.info) == 0


def test_page_asks_for_login_when_a_provider_is_configured(monkeypatch):
    monkeypatch.setattr("modules.ui.auth.is_logged_in", lambda: False)
    monkeypatch.setattr("modules.ui.auth.configured_providers", lambda: ["google"])
    at = AppTest.from_file(PAGE, default_timeout=20)
    at.run()
    assert not at.exception
    assert len(at.button) >= 1
    assert len(at.info) == 0


def test_page_opens_with_a_notice_when_the_local_bypass_is_active(monkeypatch):
    monkeypatch.setattr("modules.ui.auth.is_logged_in", lambda: False)
    monkeypatch.setattr("modules.ui.auth.dev_bypass_active", lambda: True)
    at = AppTest.from_file(PAGE, default_timeout=20)
    at.run()
    assert not at.exception
    assert len(at.warning) >= 1
    assert len(at.info) >= 1
