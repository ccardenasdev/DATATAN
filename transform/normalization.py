"""Conservative name and whitespace normalization."""

import re

import pandas as pd


def normalize_column_name(name: str) -> str:
    """Convert a column label to snake_case without altering its meaning."""
    normalized = re.sub(r"[^0-9a-zA-Z]+", "_", name.strip()).strip("_").lower()
    return re.sub(r"_+", "_", normalized)


def normalize_dataframe(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Normalize column labels and trim text values while preserving nulls."""
    result = frame.copy()
    original_columns = list(result.columns)
    result.columns = [normalize_column_name(str(column)) for column in result.columns]
    if result.columns.duplicated().any():
        duplicates = result.columns[result.columns.duplicated()].tolist()
        raise ValueError(f"Column-name normalization created duplicates: {duplicates}")

    transformations: list[str] = []
    if original_columns != list(result.columns):
        transformations.append("Normalized column names to snake_case.")
    trimmed = 0
    for column in result.select_dtypes(include=["object", "string"]).columns:
        values = result[column]
        stripped = values.str.strip()
        trimmed += int((values.notna() & values.ne(stripped)).sum())
        result[column] = stripped
    if trimmed:
        transformations.append(f"Trimmed leading/trailing whitespace in {trimmed} text values.")
    return result, transformations
