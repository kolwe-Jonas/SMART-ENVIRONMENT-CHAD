"""Tests for the authentication helpers (no real login: st.secrets is mocked)."""
import json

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
