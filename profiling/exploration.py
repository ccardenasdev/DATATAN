"""Dataset loading and descriptive profiling."""

import csv
import logging
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


def detect_csv_format(path: Path) -> tuple[str, str]:
    """Return a decodable text encoding and the detected CSV delimiter."""
    sample_bytes = path.read_bytes()[:65536]
    encoding = "utf-8-sig"
    for candidate in ("utf-8-sig", "cp1252", "latin1"):
        try:
            sample = sample_bytes.decode(candidate)
            encoding = candidate
            break
        except UnicodeDecodeError:
            continue

    try:
        delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","
    return encoding, delimiter


def load_dataset(path: Path) -> tuple[pd.DataFrame, dict[str, str]]:
    """Load a CSV while recording the detected encoding and delimiter."""
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")
    encoding, delimiter = detect_csv_format(path)
    frame = pd.read_csv(
        path,
        encoding=encoding,
        sep=delimiter,
        low_memory=False,
    )
    logger.info("Loaded %s rows and %s columns from %s", frame.shape[0], frame.shape[1], path)
    return frame, {"encoding": encoding, "delimiter": delimiter}


def profile_dataset(
    frame: pd.DataFrame, source: Path, file_format: dict[str, str]
) -> tuple[dict[str, Any], pd.DataFrame]:
    """Build JSON-ready dataset metadata and one row per column."""
    memory_bytes = int(frame.memory_usage(index=True, deep=True).sum())
    numeric_columns = frame.select_dtypes(include="number").columns
    categorical_columns = frame.select_dtypes(exclude="number").columns
    column_records: list[dict[str, Any]] = []

    for column in frame.columns:
        series = frame[column]
        record: dict[str, Any] = {
            "column": str(column),
            "dtype": str(series.dtype),
            "non_null_count": int(series.notna().sum()),
            "missing_count": int(series.isna().sum()),
            "missing_pct": round(float(series.isna().mean() * 100), 4),
            "unique_count": int(series.nunique(dropna=True)),
            "memory_bytes": int(series.memory_usage(index=False, deep=True)),
            "is_constant": bool(series.nunique(dropna=True) <= 1),
            "possible_identifier": bool(
                len(series) > 0 and series.nunique(dropna=True) == len(series)
            ),
        }
        if column in numeric_columns:
            record["statistics"] = {
                key: (None if pd.isna(value) else float(value))
                for key, value in series.describe().to_dict().items()
            }
            record["distribution"] = {}
        else:
            record["statistics"] = {}
            record["distribution"] = {
                str(key): int(value)
                for key, value in series.value_counts(dropna=False).head(20).items()
            }
        column_records.append(record)

    summary = {
        "source_file": source.name,
        "encoding": file_format["encoding"],
        "delimiter": file_format["delimiter"],
        "rows": int(frame.shape[0]),
        "columns": int(frame.shape[1]),
        "column_names": [str(column) for column in frame.columns],
        "dtypes": {str(column): str(frame[column].dtype) for column in frame.columns},
        "memory_bytes": memory_bytes,
        "numeric_columns": [str(column) for column in numeric_columns],
        "categorical_columns": [str(column) for column in categorical_columns],
        "constant_columns": [
            record["column"] for record in column_records if record["is_constant"]
        ],
        "possible_identifier_columns": [
            record["column"] for record in column_records if record["possible_identifier"]
        ],
        "exact_duplicate_rows": int(frame.duplicated().sum()),
        "descriptive_statistics": {
            str(column): {
                key: (None if pd.isna(value) else float(value))
                for key, value in frame[column].describe().to_dict().items()
            }
            for column in numeric_columns
        },
    }
    return summary, pd.DataFrame(column_records)
