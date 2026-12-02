"""Offline tests for the UN SDG API client (requests.get is mocked; values are test fixtures)."""
import pytest

from modules.services import sdg


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self):
        return self._payload


def _obs(year: float, value, location: str = "ALLAREA", reporting: str = "G") -> dict:
    return {
        "series": "TEST_SERIES",
        "seriesDescription": "Test series",
        "geoAreaCode": "148",
        "geoAreaName": "Chad",
        "timePeriodStart": year,
        "value": value,
        "source": "Test source",
        "attributes": {"Nature": "E", "Units": "PERCENT"},
        "dimensions": {"Location": location, "Reporting Type": reporting},
    }


def _payload(observations: list, total_pages: int = 1) -> dict:
    return {"size": 50, "totalElements": len(observations), "totalPages": total_pages,
            "pageNumber": 1, "data": observations}


def test_fetch_series_parses_types_and_dimensions(monkeypatch):
    payload = _payload([_obs(2001.0, "12.5", "URBAN", "N"), _obs(2000.0, "10.0")])
    monkeypatch.setattr(sdg.requests, "get", lambda *a, **k: FakeResponse(payload))
    frame = sdg.fetch_series("TEST_SERIES")
    assert list(frame["year"]) == [2000, 2001]
    assert list(frame["value"]) == [10.0, 12.5]
    assert list(frame["dim_location"]) == ["ALLAREA", "URBAN"]
    assert list(frame["dim_reporting_type"]) == ["G", "N"]
    assert set(frame["attr_nature"]) == {"E"}


def test_fetch_series_skips_null_values(monkeypatch):
    payload = _payload([_obs(2000.0, None), _obs(2001.0, "5.0")])
    monkeypatch.setattr(sdg.requests, "get", lambda *a, **k: FakeResponse(payload))
    assert list(sdg.fetch_series("TEST_SERIES")["year"]) == [2001]


def test_fetch_series_refuses_when_pagination_is_needed(monkeypatch):
    payload = _payload([_obs(2000.0, "1.0")], total_pages=2)
    monkeypatch.setattr(sdg.requests, "get", lambda *a, **k: FakeResponse(payload))
    with pytest.raises(sdg.SdgApiError):
        sdg.fetch_series("TEST_SERIES")


def test_find_area_code(monkeypatch):
    areas = [{"geoAreaCode": "148", "geoAreaName": "Chad"}, {"geoAreaCode": "4", "geoAreaName": "Afghanistan"}]
    monkeypatch.setattr(sdg.requests, "get", lambda *a, **k: FakeResponse(areas))
    assert sdg.find_area_code("chad") == "148"
    with pytest.raises(sdg.SdgApiError):
        sdg.find_area_code("Atlantis")
