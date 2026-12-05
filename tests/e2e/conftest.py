"""Playwright end-to-end fixtures for the real Streamlit application."""
from __future__ import annotations

from collections.abc import Iterator

import pandas as pd
import pytest

pytest.importorskip("playwright")

from playwright.sync_api import expect

from modules.services import storage
from tests.e2e.server import BYPASS_ENV, SNAPSHOT_CSV, run_app

expect.set_options(timeout=20_000)


@pytest.fixture(scope="session", autouse=True)
def offline_database() -> None:
    """Fill the default database from the committed snapshot when it is missing."""
    if not storage.DEFAULT_DB_PATH.exists():
        storage.save_observations(pd.read_csv(SNAPSHOT_CSV), storage.DEFAULT_DB_PATH)


@pytest.fixture(scope="session")
def app_url() -> Iterator[str]:
    """Serve the app with the local development bypass enabled."""
    with run_app({BYPASS_ENV: "1"}) as url:
        yield url


@pytest.fixture(scope="session")
def closed_app_url() -> Iterator[str]:
    """Serve the app without the local development bypass."""
    with run_app({}, drop=(BYPASS_ENV,)) as url:
        yield url
