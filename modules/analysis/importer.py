"""Read, clean and summarize user-provided tables (CSV, Excel, JSON). Pure functions, no Streamlit, no disk writes."""
from __future__ import annotations

import io
import json
import zipfile
from dataclasses import dataclass
from pathlib import PurePath

import numpy as np
import pandas as pd

MAX_BYTES = 5 * 1024 * 1024
MAX_ROWS = 100_000
MAX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
SUPPORTED_SUFFIXES = (".csv", ".xlsx", ".json")
ERROR_CODES = ("unsupported", "too_large", "unreadable", "too_many_rows", "empty", "bad_columns")
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
LONG_COLUMNS = ["group", "year", "indicator", "value"]
SUMMARY_COLUMNS = [
    "group", "indicator", "points", "first_year", "last_year", "first_value",
    "last_value", "change", "mean", "min", "max", "slope_per_year",
]


class ImportDataError(ValueError):
    """Raised when a file cannot be read or respects no limit. `code` is one of ERROR_CODES (used as i18n key)."""

    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


@dataclass(frozen=True)
class CleanReport:
    """What the cleaning kept and dropped, counted in observations (one value of one column in one row)."""

    observations_in: int
    observations_out: int
    dropped_missing_year: int
    dropped_missing_value: int
    dropped_out_of_range: int
    merged_duplicates: int


@dataclass(frozen=True)
class CleanResult:
    """Tidy data (columns group, year, indicator, value) and its cleaning report."""

    data: pd.DataFrame
    report: CleanReport


def neutralize_formulas(
    frame: pd.DataFrame, columns: tuple[str, ...] = ("group", "indicator")
) -> pd.DataFrame:
    """Return a copy where text cells starting with a spreadsheet formula character get a leading apostrophe."""
    safe = frame.copy()
    for column in columns:
        if column in safe.columns:
            safe[column] = safe[column].map(
                lambda cell: "'" + cell if isinstance(cell, str) and cell.startswith(FORMULA_PREFIXES) else cell
            )
    return safe


def _read_csv(content: bytes) -> pd.DataFrame:
    text = ""
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            text = content.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    return pd.read_csv(io.StringIO(text), sep=None, engine="python", nrows=MAX_ROWS + 1)


def _read_json(content: bytes) -> pd.DataFrame:
    payload = json.loads(content.decode("utf-8-sig"))
    if isinstance(payload, dict):
        lists = [value for value in payload.values() if isinstance(value, list)]
        if len(lists) == 1 and all(isinstance(item, dict) for item in lists[0]):
            payload = lists[0]
    if isinstance(payload, list):
        return pd.json_normalize(payload)
    if isinstance(payload, dict):
        return pd.DataFrame(payload)
    raise ImportDataError("unreadable", "unsupported JSON structure")


def _check_zip_size(content: bytes) -> None:
    """Reject .xlsx files whose uncompressed content is suspiciously large (zip bomb protection)."""
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            total = sum(info.file_size for info in archive.infolist())
    except zipfile.BadZipFile as error:
        raise ImportDataError("unreadable", "not a valid .xlsx file") from error
    if total > MAX_UNCOMPRESSED_BYTES:
        raise ImportDataError("too_large", f"{total} bytes once uncompressed")


def read_table(content: bytes, filename: str) -> pd.DataFrame:
    """Parse an uploaded file into a DataFrame, enforcing size and row limits."""
    if len(content) > MAX_BYTES:
        raise ImportDataError("too_large", f"{len(content)} bytes")
    suffix = PurePath(filename).suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ImportDataError("unsupported", suffix)
    try:
        if suffix == ".csv":
            frame = _read_csv(content)
        elif suffix == ".xlsx":
            _check_zip_size(content)
            frame = pd.read_excel(io.BytesIO(content), engine="openpyxl", nrows=MAX_ROWS + 1)
        else:
            frame = _read_json(content)
    except ImportDataError:
        raise
    except Exception as error:
        raise ImportDataError("unreadable", str(error)) from error
    if frame.empty:
        raise ImportDataError("empty")
    if len(frame) > MAX_ROWS:
        raise ImportDataError("too_many_rows", str(len(frame)))
    frame.columns = [str(column).strip() for column in frame.columns]
    return frame


def _to_number(series: pd.Series) -> pd.Series:
    """Convert to numbers; accepts decimal commas, a trailing % and spaces; NaN when impossible."""
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    text = series.astype(str).str.strip()
    text = text.str.replace("%", "", regex=False).str.replace("\u00a0", "", regex=False)
    text = text.str.replace(" ", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(text, errors="coerce")


def _to_year(series: pd.Series) -> pd.Series:
    """Extract an integer year from a year column or a date column (NaN when impossible)."""
    numeric = _to_number(series)
    is_year = numeric.between(1000, 3000) & (numeric % 1 == 0)
    if int(is_year.sum()) >= max(1, int(series.notna().sum()) // 2):
        return numeric.where(is_year)
    return pd.to_datetime(series, errors="coerce").dt.year.astype("float64")


def numeric_like_columns(table: pd.DataFrame, exclude: list[str] | None = None, min_share: float = 0.5) -> list[str]:
    """Columns where at least `min_share` of the filled cells can be read as numbers (decimal commas included)."""
    skipped = set(exclude or [])
    found: list[str] = []
    for column in table.columns:
        if column in skipped:
            continue
        filled = int(table[column].notna().sum())
        if filled and int(_to_number(table[column]).notna().sum()) / filled >= min_share:
            found.append(column)
    return found


def clean_table(
    table: pd.DataFrame,
    year_column: str,
    value_columns: list[str],
    group_column: str | None = None,
    percent: bool = True,
) -> CleanResult:
    """Turn a user table into tidy long data and report what was dropped."""
    wanted = [year_column, *value_columns, *([group_column] if group_column else [])]
    missing = [column for column in wanted if column not in table.columns]
    if missing or not value_columns:
        raise ImportDataError("bad_columns", ", ".join(missing))
    years = _to_year(table[year_column])
    groups = table[group_column].astype(str).str.strip() if group_column else pd.Series("all", index=table.index)
    frames = [
        pd.DataFrame({"group": groups, "year": years, "indicator": column, "value": _to_number(table[column])})
        for column in value_columns
    ]
    long = pd.concat(frames, ignore_index=True)
    observations_in = len(long)
    year_ok = long["year"].notna()
    dropped_year = int((~year_ok).sum())
    long = long[year_ok]
    value_ok = long["value"].notna()
    dropped_value = int((~value_ok).sum())
    long = long[value_ok]
    dropped_range = 0
    if percent:
        in_range = long["value"].between(0, 100)
        dropped_range = int((~in_range).sum())
        long = long[in_range]
    before = len(long)
    long = (
        long.assign(year=long["year"].astype(int))
        .groupby(["group", "year", "indicator"], as_index=False, sort=True)["value"]
        .mean()
    )
    report = CleanReport(
        observations_in=observations_in,
        observations_out=len(long),
        dropped_missing_year=dropped_year,
        dropped_missing_value=dropped_value,
        dropped_out_of_range=dropped_range,
        merged_duplicates=before - len(long),
    )
    return CleanResult(long[LONG_COLUMNS], report)


def summarize(data: pd.DataFrame) -> pd.DataFrame:
    """One row per (group, indicator): coverage, values, change, mean, min, max and slope."""
    rows = []
    for (group, indicator), part in data.groupby(["group", "indicator"], sort=True):
        part = part.sort_values("year")
        years = part["year"].to_numpy(dtype=float)
        values = part["value"].to_numpy(dtype=float)
        slope = float("nan")
        if len(part) >= 3 and years.max() > years.min():
            slope = float(np.polyfit(years, values, 1)[0])
        rows.append(
            {
                "group": group,
                "indicator": indicator,
                "points": len(part),
                "first_year": int(years[0]),
                "last_year": int(years[-1]),
                "first_value": float(values[0]),
                "last_value": float(values[-1]),
                "change": float(values[-1] - values[0]),
                "mean": float(values.mean()),
                "min": float(values.min()),
                "max": float(values.max()),
                "slope_per_year": slope,
            }
        )
    return pd.DataFrame(rows, columns=SUMMARY_COLUMNS)
