"""Schema and domain validation with explicit severity levels."""

from typing import Any

import pandas as pd

SCORE_COLUMNS = (
    "punt_ingles",
    "punt_matematicas",
    "punt_sociales_ciudadanas",
    "punt_c_naturales",
    "punt_lectura_critica",
)
REQUIRED_COLUMNS = (
    "estu_edad",
    *SCORE_COLUMNS,
    "punt_global",
)
SEVERITIES = ("INFO", "WARNING", "ERROR", "CRITICAL")


def _result(severity: str, check: str, message: str) -> dict[str, str]:
    return {"severity": severity, "check": check, "message": message}


def validate_data(frame: pd.DataFrame, input_rows: int | None = None) -> list[dict[str, Any]]:
    """Validate required fields, score bounds, and row-count preservation."""
    results: list[dict[str, Any]] = []
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        results.append(
            _result("CRITICAL", "required_columns", f"Missing required columns: {missing}")
        )
        return results

    results.append(_result("INFO", "required_columns", "All required columns are present."))
    non_numeric = [
        column
        for column in REQUIRED_COLUMNS
        if not pd.api.types.is_numeric_dtype(frame[column].dtype)
    ]
    if non_numeric:
        results.append(
            _result("ERROR", "numeric_types", f"Expected numeric values in: {non_numeric}")
        )
    else:
        results.append(
            _result("INFO", "numeric_types", "Required numeric fields have numeric dtypes.")
        )

    invalid_scores: list[str] = []
    for column in SCORE_COLUMNS:
        if column not in non_numeric:
            invalid = frame[column].notna() & ~frame[column].between(0, 100)
            if invalid.any():
                invalid_scores.append(f"{column}: {int(invalid.sum())} outside [0, 100]")
    if "punt_global" not in non_numeric:
        invalid_global = frame["punt_global"].notna() & ~frame["punt_global"].between(0, 500)
        if invalid_global.any():
            invalid_scores.append(f"punt_global: {int(invalid_global.sum())} outside [0, 500]")
    if invalid_scores:
        results.append(_result("ERROR", "score_ranges", "; ".join(invalid_scores)))
    else:
        results.append(
            _result("INFO", "score_ranges", "Observed scores are within known score bounds.")
        )

    missing_values = {
        column: int(frame[column].isna().sum())
        for column in REQUIRED_COLUMNS
        if frame[column].isna().any()
    }
    if missing_values:
        results.append(
            _result("WARNING", "required_values", f"Missing values retained: {missing_values}")
        )
    else:
        results.append(
            _result("INFO", "required_values", "Required fields contain no missing values.")
        )

    if input_rows is not None and len(frame) != input_rows:
        results.append(
            _result(
                "CRITICAL",
                "row_count",
                f"Row count changed from {input_rows} to {len(frame)}.",
            )
        )
    else:
        results.append(
            _result(
                "INFO",
                "row_count",
                f"Input and output row counts match ({len(frame)} rows).",
            )
        )
    duplicate_count = int(frame.duplicated().sum())
    if duplicate_count:
        results.append(
            _result(
                "WARNING",
                "duplicates",
                f"{duplicate_count} exact duplicate rows retained; no student key is available.",
            )
        )
    return results


def has_critical_errors(results: list[dict[str, Any]]) -> bool:
    """Return whether validation contains a blocking finding."""
    return any(result["severity"] == "CRITICAL" for result in results)
