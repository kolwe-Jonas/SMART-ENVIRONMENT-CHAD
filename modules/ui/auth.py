"""Authentication helpers on top of Streamlit's OIDC login (st.login). Pages protected by require_login fail closed."""
from __future__ import annotations

import os

import streamlit as st

from modules.i18n import t

KNOWN_PROVIDERS = ("google", "microsoft")
DEV_BYPASS_ENV = "SMART_ALLOW_DEV_BYPASS"
LOCAL_HOSTS = ("localhost", "127.0.0.1")
PROXY_HEADERS = ("X-Forwarded-For", "X-Forwarded-Host", "X-Real-IP", "Forwarded")


def configured_providers() -> list[str]:
    """Return the known providers declared as [auth.<provider>] in secrets.toml; empty if auth is not usable.

    Authentication needs redirect_uri and cookie_secret in [auth]; without them no provider is offered.
    """
    try:
        section = st.secrets["auth"]
        if "redirect_uri" not in section or "cookie_secret" not in section:
            return []
        return [name for name in KNOWN_PROVIDERS if name in section]
    except Exception:  # Streamlit raises several error types for a missing secrets file or [auth] section
        return []


def is_logged_in() -> bool:
    """Return True when the current session has a logged-in identity."""
    try:
        return bool(st.user.is_logged_in)
    except Exception:  # no identity available (auth not configured, no script context)
        return False


def _display_name() -> str:
    try:
        return str(st.user.get("name") or st.user.get("email") or "")
    except Exception:  # identity not available
        return ""


def _host_is_local() -> bool:
    """Return True when the page is reached through localhost or 127.0.0.1 (Host request header)."""
    try:
        headers = st.context.headers
        if any(header in headers for header in PROXY_HEADERS):
            return False
        host = str(headers.get("Host", "")).split(":")[0].lower()
    except Exception:  # headers unavailable (tests, no script context): treat as not local
        return False
    return host in LOCAL_HOSTS


def dev_bypass_active() -> bool:
    """Require the exact environment value; the address check is defense in depth, not a substitute for omitting it on servers."""
    return os.environ.get(DEV_BYPASS_ENV) == "1" and _host_is_local()


def require_login(lang: str) -> None:
    """Stop the page unless the user is logged in. Without a valid auth configuration the page stays closed."""
    if is_logged_in():
        return
    if dev_bypass_active():
        st.warning(t("dev_bypass_banner", lang))
        return
    providers = configured_providers()
    st.subheader(t("login_required_title", lang))
    if not providers:
        st.warning(t("auth_not_configured", lang))
        st.stop()
    st.write(t("login_required_text", lang))
    for provider in providers:
        st.button(t(f"login_{provider}", lang), key=f"login_{provider}", on_click=st.login, args=[provider])
    st.stop()


def render_account_box(lang: str) -> None:
    """Sidebar: name and logout button when logged in, otherwise login buttons for the configured providers."""
    if is_logged_in():
        st.sidebar.caption(t("signed_in_as", lang, name=_display_name()))
        st.sidebar.button(t("logout", lang), key="logout_button", on_click=st.logout)
        return
    for provider in configured_providers():
        st.sidebar.button(
            t(f"login_{provider}", lang), key=f"sidebar_login_{provider}", on_click=st.login, args=[provider]
        )
