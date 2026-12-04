"""Shared data access for pages: builds the dataset on first use and caches it by database modification time."""
from __future__ import annotations

import sqlite3

import pandas as pd
import requests
import streamlit as st

from modules.analysis import bootstrap
from modules.analysis.dataset import DatasetError
from modules.i18n import t
from modules.services import storage
from modules.services.sdg import SdgApiError
from modules.services.worldbank import WorldBankError
from modules.ui.loading import loading

LOAD_ERRORS = (
    requests.RequestException,
    SdgApiError,
    WorldBankError,
    DatasetError,
    sqlite3.Error,
    OSError,
    ValueError,
    KeyError,
)


@st.cache_data
def _load(db_mtime: float) -> pd.DataFrame:
    return storage.load_observations()


def _db_mtime() -> float:
    path = storage.DEFAULT_DB_PATH
    return path.stat().st_mtime if path.exists() else 0.0


def get_observations(lang: str, stop_on_error: bool = True) -> pd.DataFrame:
    """Return the unified dataset, building it on first use.

    On failure: with stop_on_error, show a translated error and stop the page; otherwise show a translated
    notice and return an empty DataFrame.
    """
    try:
        if not storage.DEFAULT_DB_PATH.exists():
            with loading(t("data_building", lang)):
                bootstrap.ensure_dataset_or_snapshot()  # called through the module so tests can replace it
        notice = bootstrap.snapshot_in_use()
        if notice is not None:
            st.info(t("snapshot_notice", lang, date=notice))
        return _load(_db_mtime())
    except LOAD_ERRORS:
        if stop_on_error:
            st.error(t("data_unavailable", lang))
            st.stop()
        st.info(t("data_unavailable", lang))
        return pd.DataFrame(columns=["indicator", "location", "year", "value"])
