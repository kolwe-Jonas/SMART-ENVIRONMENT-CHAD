"""Tests for the authentication helpers (no real login: st.secrets is mocked)."""
import json
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from modules.i18n import I18N_DIR
from modules.ui import auth

SHARED = {"redirect_uri": "http://localhost:8501/oauth2callback", "cookie_secret": "test-only"}


def test_providers_are_listed_in_known_order(monkeypatch):
    secrets = {"auth": {**SHARED, "microsoft": {"client_id": "x"}, "google": {"client_id": "y"}}}
    monkeypatch.setattr(auth.st, "secrets", secrets)
    assert auth.configured_providers() == ["google", "microsoft"]


def test_missing_shared_settings_means_not_configured(monkeypatch):
    monkeypatch.setattr(auth.st, "secrets", {"auth": {"google": {"client_id": "y"}}})
    assert auth.configured_providers() == []


def test_missing_secrets_means_not_configured(monkeypatch):
    class Broken:
        def __getitem__(self, key):
            raise KeyError(key)

    monkeypatch.setattr(auth.st, "secrets", Broken())
    assert auth.configured_providers() == []


def test_every_provider_has_a_login_label():
    keys = set(json.loads((I18N_DIR / "fr.json").read_text(encoding="utf-8")))
    for provider in auth.KNOWN_PROVIDERS:
        assert f"login_{provider}" in keys


def test_dev_bypass_needs_the_exact_env_value_and_a_local_host(monkeypatch):
    monkeypatch.setattr(auth, "_host_is_local", lambda: True)
    monkeypatch.setattr(auth, "_server_is_loopback", lambda: True)
    monkeypatch.delenv(auth.DEV_BYPASS_ENV, raising=False)
    assert auth.dev_bypass_active() is False
    monkeypatch.setenv(auth.DEV_BYPASS_ENV, "yes")
    assert auth.dev_bypass_active() is False
    monkeypatch.setenv(auth.DEV_BYPASS_ENV, "1")
    assert auth.dev_bypass_active() is True
    monkeypatch.setattr(auth, "_host_is_local", lambda: False)
    assert auth.dev_bypass_active() is False


@pytest.mark.parametrize(
    ("address", "raises", "expected"),
    [
        ("localhost", False, True),
        ("127.0.0.1", False, True),
        ("LOCALHOST", False, True),
        ("0.0.0.0", False, False),
        ("", False, False),
        (None, False, False),
        (None, True, False),
    ],
)
def test_server_is_loopback_uses_server_address(monkeypatch, address, raises, expected):
    def get_option(option):
        assert option == "server.address"
        if raises:
            raise RuntimeError("configuration unavailable")
        return address

    monkeypatch.setattr(auth.st, "get_option", get_option)
    assert auth._server_is_loopback() is expected


def test_host_check_accepts_only_local_hosts(monkeypatch):
    for header, expected in (
        ("localhost:8501", True),
        ("127.0.0.1:8501", True),
        ("example.com", False),
        ("localhost.evil.com", False),
        ("", False),
    ):
        monkeypatch.setattr(auth.st, "context", SimpleNamespace(headers={"Host": header}), raising=False)
        assert auth._host_is_local() is expected


def test_host_check_fails_closed_when_headers_are_unavailable(monkeypatch):
    class Broken:
        @property
        def headers(self):
            raise RuntimeError("no context")

    monkeypatch.setattr(auth.st, "context", Broken(), raising=False)
    assert auth._host_is_local() is False


@pytest.mark.parametrize("env_value", ["true", "11", " 1", "0", ""])
def test_dev_bypass_rejects_non_exact_env_values(monkeypatch, env_value):
    monkeypatch.setenv(auth.DEV_BYPASS_ENV, env_value)
    monkeypatch.setattr(auth, "_host_is_local", lambda: True)
    assert auth.dev_bypass_active() is False


@pytest.mark.parametrize("proxy_header", auth.PROXY_HEADERS)
def test_host_check_rejects_proxy_headers(monkeypatch, proxy_header):
    headers = {"Host": "localhost:8501", proxy_header: "1.2.3.4"}
    monkeypatch.setattr(auth.st, "context", SimpleNamespace(headers=headers), raising=False)
    assert auth._host_is_local() is False


def test_require_login_stops_when_host_is_not_local_even_with_bypass_enabled(monkeypatch):
    monkeypatch.setenv(auth.DEV_BYPASS_ENV, "1")
    monkeypatch.setattr(auth, "is_logged_in", lambda: False)
    monkeypatch.setattr(auth, "_host_is_local", lambda: False)
    monkeypatch.setattr(auth, "configured_providers", lambda: [])

    def app():
        from modules.ui import auth

        auth.require_login("fr")
        auth.st.info("continued")

    at = AppTest.from_function(app).run()
    assert not at.exception
    assert len(at.warning) >= 1
    assert len(at.info) == 0
