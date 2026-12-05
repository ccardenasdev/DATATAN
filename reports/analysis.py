"""Descriptive analysis restricted to validated processed data."""

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

from config.settings import (
    ANALYSIS_REPORT_DIR,
    AUDIT_PATH,
    PROCESSED_DATA_PATH,
)

SCORE_COLUMNS = (
    "punt_ingles",
    "punt_matematicas",
    "punt_sociales_ciudadanas",
    "punt_c_naturales",
    "punt_lectura_critica",
    "punt_global",
)


def load_validated_data(
    data_path: Path = PROCESSED_DATA_PATH, audit_path: Path = AUDIT_PATH
) -> pd.DataFrame:
    """Load Parquet only when its matching audit confirms no critical errors."""
    if not audit_path.is_file():
        raise FileNotFoundError(f"Validation audit not found: {audit_path}")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    validation = audit.get("validation", [])
    if not validation or any(item.get("severity") == "CRITICAL" for item in validation):
        raise ValueError("Processed data has no passing validation audit.")
    if not data_path.is_file():
        raise FileNotFoundError(f"Processed dataset not found: {data_path}")
    if audit.get("processed_file") != data_path.name:
        raise ValueError("The audit does not refer to the requested processed dataset.")
    digest = hashlib.sha256()
    with data_path.open("rb") as processed_file:
        for chunk in iter(lambda: processed_file.read(1024 * 1024), b""):
            digest.update(chunk)
    if audit.get("processed_sha256") != digest.hexdigest():
        raise ValueError("Processed data does not match the file recorded in its audit.")
    return pd.read_parquet(data_path)


def build_analysis(frame: pd.DataFrame) -> dict[str, Any]:
    """Summarize score distributions and selected observed groupings."""
    scores = {
        column: {
            "count": int(frame[column].count()),
            "mean": float(frame[column].mean()),
            "median": float(frame[column].median()),
            "std": float(frame[column].std()),
            "min": float(frame[column].min()),
            "max": float(frame[column].max()),
        }
        for column in SCORE_COLUMNS
        if column in frame.columns and frame[column].notna().any()
    }
    group_summaries: dict[str, Any] = {}
    for group_column in ("estu_genero", "cole_naturaleza"):
        if group_column not in frame.columns:
            continue
        grouped = frame.groupby(group_column, dropna=False)[
            [column for column in SCORE_COLUMNS if column in frame.columns]
        ].agg(["count", "mean", "median"])
        group_summaries[group_column] = json.loads(
            grouped.to_json(orient="index", double_precision=4)
        )
    return {
        "records": int(len(frame)),
        "score_summary": scores,
        "group_summaries": group_summaries,
        "interpretation_note": (
            "The source contains exact duplicate rows; counts are row counts, not verified "
            "unique-student counts. No causal conclusions are drawn."
        ),
    }


def generate_analysis(
    data_path: Path = PROCESSED_DATA_PATH,
    audit_path: Path = AUDIT_PATH,
    output_dir: Path = ANALYSIS_REPORT_DIR,
) -> dict[str, Any]:
    """Write JSON and Markdown summaries from validated processed data."""
    frame = load_validated_data(data_path, audit_path)
    summary = build_analysis(frame)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "analysis_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    lines = [
        "# Saber 11 descriptive analysis",
        "",
        f"Validated records: {summary['records']:,}",
        "",
        "| Score | Count | Mean | Median | Min | Max |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for column, stats in summary["score_summary"].items():
        lines.append(
            f"| {column} | {stats['count']:,} | {stats['mean']:.2f} | "
            f"{stats['median']:.2f} | {stats['min']:.0f} | {stats['max']:.0f} |"
        )
    lines.extend(["", f"> {summary['interpretation_note']}", ""])
    (output_dir / "analysis_summary.md").write_text("\n".join(lines), encoding="utf-8")
    return summary
