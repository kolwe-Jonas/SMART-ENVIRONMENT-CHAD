"""Offline tests for the World Bank client (requests.get is mocked)."""
import pytest

from modules.services import worldbank


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self):
        return self._payload


def _item(year: str, value):
    return {
        "indicator": {"id": "X.TEST", "value": "Test indicator"},
        "country": {"id": "TD", "value": "Chad"},
        "countryiso3code": "TCD",
        "date": year,
        "value": value,
    }


def test_fetch_indicator_parses_and_drops_nulls(monkeypatch):
    payload = [{"page": 1, "pages": 1}, [_item("2022", 50.5), _item("2021", None), _item("2020", 48.0)]]
    monkeypatch.setattr(worldbank.requests, "get", lambda *a, **k: FakeResponse(payload))
    frame = worldbank.fetch_indicator("X.TEST")
    assert list(frame["year"]) == [2020, 2022]
    assert list(frame["value"]) == [48.0, 50.5]
    assert set(frame["country_iso3"]) == {"TCD"}


def test_fetch_indicator_raises_on_api_error(monkeypatch):
    payload = [{"message": [{"id": "120", "key": "Invalid value"}]}]
    monkeypatch.setattr(worldbank.requests, "get", lambda *a, **k: FakeResponse(payload))
    with pytest.raises(worldbank.WorldBankError):
        worldbank.fetch_indicator("BAD.CODE")


def test_fetch_all_stacks_every_indicator(monkeypatch):
    payload = [{"page": 1, "pages": 1}, [_item("2022", 10.0)]]
    monkeypatch.setattr(worldbank.requests, "get", lambda *a, **k: FakeResponse(payload))
    frame = worldbank.fetch_all()
    assert set(frame["key"]) == set(worldbank.INDICATORS)
    assert list(frame.columns) == worldbank.COLUMNS
