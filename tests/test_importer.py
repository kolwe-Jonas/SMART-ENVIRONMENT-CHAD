"""Tests for the user-file importer (fictional data)."""
import io
import json
import zipfile

import pandas as pd
import pytest

from modules.analysis import importer
from modules.i18n import I18N_DIR


def _table() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "region": ["A", "A", "A", "B", "B"],
            "year": [2020, 2021, 2021, 2020, "abc"],
            "water": ["10,5", "20", "30", "x", "40"],
        }
    )


def test_read_csv_detects_the_delimiter():
    content = "region;year;value\nA;2020;12.5\nB;2021;14\n".encode("utf-8")
    table = importer.read_table(content, "data.csv")
    assert list(table.columns) == ["region", "year", "value"]
    assert len(table) == 2


@pytest.mark.parametrize("prefix", importer.FORMULA_PREFIXES)
def test_neutralize_formulas_only_changes_text_label_columns(prefix):
    original = pd.DataFrame(
        {
            "group": [f"{prefix}group", "normal group"],
            "indicator": [f"{prefix}indicator", "normal indicator"],
            "value": [f"{prefix}value", 12.5],
        }
    )
    unchanged = original.copy(deep=True)

    safe = importer.neutralize_formulas(original)

    assert safe.loc[0, "group"] == f"'{prefix}group"
    assert safe.loc[0, "indicator"] == f"'{prefix}indicator"
    assert safe.loc[1, "group"] == "normal group"
    assert safe.loc[1, "indicator"] == "normal indicator"
    pd.testing.assert_series_equal(safe["value"], original["value"])
    pd.testing.assert_frame_equal(original, unchanged)


def test_read_json_records_and_wrapped_records():
    records = [{"year": 2020, "value": 1.0}, {"year": 2021, "value": 2.0}]
    assert len(importer.read_table(json.dumps(records).encode(), "x.json")) == 2
    assert len(importer.read_table(json.dumps({"data": records}).encode(), "x.json")) == 2


def test_read_excel_roundtrip(tmp_path):
    pytest.importorskip("openpyxl")
    path = tmp_path / "t.xlsx"
    pd.DataFrame({"year": [2020, 2021], "value": [1.0, 2.0]}).to_excel(path, index=False)
    table = importer.read_table(path.read_bytes(), "t.xlsx")
    assert list(table["year"]) == [2020, 2021]


def test_rejects_unsupported_oversized_and_empty_files():
    with pytest.raises(importer.ImportDataError) as unsupported:
        importer.read_table(b"x", "data.exe")
    assert unsupported.value.code == "unsupported"
    with pytest.raises(importer.ImportDataError) as too_large:
        importer.read_table(b"a" * (importer.MAX_BYTES + 1), "data.csv")
    assert too_large.value.code == "too_large"
    with pytest.raises(importer.ImportDataError) as empty:
        importer.read_table(b"[]", "data.json")
    assert empty.value.code == "empty"


def test_clean_table_reports_every_drop_and_merges_duplicates():
    result = importer.clean_table(_table(), "year", ["water"], "region", percent=True)
    report = result.report
    assert report.observations_in == 5
    assert report.dropped_missing_year == 1
    assert report.dropped_missing_value == 1
    assert report.dropped_out_of_range == 0
    assert report.merged_duplicates == 1
    assert report.observations_out == 2
    merged = result.data[(result.data["group"] == "A") & (result.data["year"] == 2021)]
    assert merged["value"].iloc[0] == pytest.approx(25.0)


def test_out_of_range_values_are_dropped_only_in_percent_mode():
    table = pd.DataFrame({"year": [2020, 2021, 2022], "v": [50, 150, -5]})
    assert importer.clean_table(table, "year", ["v"], percent=True).report.dropped_out_of_range == 2
    assert importer.clean_table(table, "year", ["v"], percent=False).report.observations_out == 3


def test_dates_are_converted_to_years():
    table = pd.DataFrame({"date": ["2019-05-01", "2020-07-15"], "v": [1.0, 2.0]})
    result = importer.clean_table(table, "date", ["v"], percent=False)
    assert list(result.data["year"]) == [2019, 2020]


def test_bad_columns_raise():
    table = pd.DataFrame({"year": [2020], "v": [1.0]})
    with pytest.raises(importer.ImportDataError) as error:
        importer.clean_table(table, "nope", ["v"])
    assert error.value.code == "bad_columns"


def test_summarize_computes_change_and_slope():
    data = pd.DataFrame(
        {"group": ["A"] * 4, "year": [2000, 2001, 2002, 2003], "indicator": ["v"] * 4, "value": [10.0, 12.0, 14.0, 16.0]}
    )
    row = importer.summarize(data).iloc[0]
    assert row["points"] == 4
    assert row["change"] == pytest.approx(6.0)
    assert row["slope_per_year"] == pytest.approx(2.0)
    assert (row["first_year"], row["last_year"]) == (2000, 2003)


def test_slope_is_undefined_with_fewer_than_three_points():
    data = pd.DataFrame({"group": ["A", "A"], "year": [2000, 2001], "indicator": ["v", "v"], "value": [1.0, 2.0]})
    assert pd.isna(importer.summarize(data).iloc[0]["slope_per_year"])


def test_every_error_code_and_summary_column_has_a_translation():
    keys = set(json.loads((I18N_DIR / "fr.json").read_text(encoding="utf-8"))
    )
    for code in importer.ERROR_CODES:
        assert f"import_error_{code}" in keys
    for column in importer.SUMMARY_COLUMNS:
        assert f"col_{column}" in keys


def test_numeric_like_columns_accepts_decimal_commas_and_skips_text():
    table = pd.DataFrame(
        {"region": ["A", "B", "C"], "v1": ["1,5", "2", "x"], "v2": ["a", "b", "1"], "v3": [1.0, 2.0, None]}
    )
    assert importer.numeric_like_columns(table) == ["v1", "v3"]
    assert importer.numeric_like_columns(table, exclude=["v1"]) == ["v3"]


def test_xlsx_zip_bomb_is_rejected_before_parsing():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("xl/big.xml", b"0" * (importer.MAX_UNCOMPRESSED_BYTES + 1))
    assert len(buffer.getvalue()) < importer.MAX_BYTES
    with pytest.raises(importer.ImportDataError) as error:
        importer.read_table(buffer.getvalue(), "bomb.xlsx")
    assert error.value.code == "too_large"


def test_too_many_rows_is_rejected():
    content = ("year,v\n" + "2020,1\n" * (importer.MAX_ROWS + 1)).encode()
    with pytest.raises(importer.ImportDataError) as error:
        importer.read_table(content, "big.csv")
    assert error.value.code == "too_many_rows"
