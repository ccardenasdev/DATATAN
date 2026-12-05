"""Write machine-readable and human-readable profiling outputs."""

import json
from pathlib import Path
from typing import Any

from config.settings import PROFILING_REPORT_DIR, RAW_DATA_PATH
from profiling.data_quality import assess_data_quality, quality_dimensions
from profiling.exploration import load_dataset, profile_dataset


def generate_profiling_report(
    source: Path = RAW_DATA_PATH, output_dir: Path = PROFILING_REPORT_DIR
) -> dict[str, Any]:
    """Profile the source and write reports without modifying it."""
    frame, file_format = load_dataset(source)
    summary, columns_profile = profile_dataset(frame, source, file_format)
    findings = assess_data_quality(frame)
    output_dir.mkdir(parents=True, exist_ok=True)

    (output_dir / "dataset_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    columns_profile.to_csv(output_dir / "columns_profile.csv", index=False, encoding="utf-8")
    missing = columns_profile.loc[
        columns_profile["missing_count"] > 0,
        ["column", "dtype", "missing_count", "missing_pct"],
    ]
    missing.to_csv(output_dir / "missing_values.csv", index=False, encoding="utf-8")
    (output_dir / "duplicate_analysis.json").write_text(
        json.dumps(
            {
                "exact_duplicate_rows": summary["exact_duplicate_rows"],
                "rows_in_duplicate_groups": int(frame.duplicated(keep=False).sum()),
                "total_rows": len(frame),
                "student_identifier_available": False,
                "deduplicated": False,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    sections = [
        "# Data quality report",
        "",
        f"Source: `{source.name}` ({summary['rows']:,} rows, {summary['columns']} columns).",
        "",
        "## Quality dimensions",
        "",
        "| Dimension | Status | Evidence |",
        "|---|---|---|",
    ]
    sections.extend(
        f"| {item['dimension']} | {item['status']} | {item['evidence']} |"
        for item in quality_dimensions()
    )
    sections.extend(["", "## Findings", ""])
    if findings:
        sections.extend(
            [
                (
                    "| Finding | Evidence | Records | Affected | Risk | Possible "
                    "solution | Priority | Proposed rule |"
                ),
                "|---|---|---:|---:|---|---|---|---|",
            ]
        )
        for item in findings:
            sections.append(
                "| {finding} | {evidence} | {records_affected:,} | {affected_pct:.2f}% | "
                "{risk} | {possible_solution} | {priority} | {proposed_rule} |".format(**item)
            )
    else:
        sections.append("No tested anomaly was found. This is not proof of overall data quality.")
    (output_dir / "data_quality_report.md").write_text("\n".join(sections) + "\n", encoding="utf-8")

    top_missing = columns_profile.sort_values("missing_count", ascending=False).head(5)
    summary_lines = [
        "# Profiling summary",
        "",
        f"- Source: `{source.name}`",
        f"- Shape: {summary['rows']:,} rows × {summary['columns']} columns",
        f"- Encoding / delimiter: `{file_format['encoding']}` / `{file_format['delimiter']}`",
        f"- Memory in loaded DataFrame: {summary['memory_bytes']:,} bytes",
        f"- Exact duplicate rows beyond first occurrence: {summary['exact_duplicate_rows']:,}",
        f"- Constant columns: {', '.join(summary['constant_columns']) or 'none'}",
        (
            "- Possible unique identifiers: "
            f"{', '.join(summary['possible_identifier_columns']) or 'none'}"
        ),
        "",
        "## Columns with most missing values",
        "",
        "| Column | Missing | Percent |",
        "|---|---:|---:|",
    ]
    summary_lines.extend(
        f"| {row.column} | {row.missing_count:,} | {row.missing_pct:.2f}% |"
        for row in top_missing.itertuples(index=False)
        if row.missing_count
    )
    if not any(row.missing_count for row in top_missing.itertuples(index=False)):
        summary_lines.append("| None | 0 | 0.00% |")
    summary_lines.extend(
        [
            "",
            (
                "Exact duplicates are reported, not removed: no student key "
                "was supplied, and identical rows alone do not establish identity."
            ),
            "Accuracy and representativeness cannot be confirmed from this file alone.",
        ]
    )
    (output_dir / "profiling_summary.md").write_text(
        "\n".join(summary_lines) + "\n", encoding="utf-8"
    )
    return summary
