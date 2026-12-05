"""Evidence-based, non-destructive data-quality checks."""

from typing import Any

import pandas as pd

Finding = dict[str, Any]


def _finding(
    *,
    name: str,
    evidence: str,
    affected: int,
    rows: int,
    risk: str,
    solution: str,
    priority: str,
    proposed_rule: str,
) -> Finding:
    return {
        "finding": name,
        "evidence": evidence,
        "records_affected": affected,
        "affected_pct": round(affected / rows * 100, 4) if rows else 0.0,
        "risk": risk,
        "possible_solution": solution,
        "priority": priority,
        "proposed_rule": proposed_rule,
    }


def assess_data_quality(frame: pd.DataFrame) -> list[Finding]:
    """Report observable anomalies without changing or removing any rows."""
    rows = len(frame)
    findings: list[Finding] = []

    for column in frame.columns:
        missing = int(frame[column].isna().sum())
        if missing:
            findings.append(
                _finding(
                    name=f"Missing values in {column}",
                    evidence=f"{missing} of {rows} records are null in this column.",
                    affected=missing,
                    rows=rows,
                    risk="Analyses using this field have fewer usable records.",
                    solution=(
                        "Keep missing values explicit; decide per analysis whether to exclude them."
                    ),
                    priority="medium" if missing / max(rows, 1) >= 0.05 else "low",
                    proposed_rule=(
                        "Do not impute or drop rows without a documented, field-specific rationale."
                    ),
                )
            )
        if pd.api.types.is_object_dtype(frame[column].dtype):
            text = frame[column].dropna().astype(str)
            whitespace = int(text.str.contains(r"^\s|\s$", regex=True).sum())
            if whitespace:
                findings.append(
                    _finding(
                        name=f"Outer whitespace in {column}",
                        evidence=(
                            f"{whitespace} non-null values have leading or trailing whitespace."
                        ),
                        affected=whitespace,
                        rows=rows,
                        risk="Equivalent categories may be counted separately.",
                        solution="Trim only the affected string values.",
                        priority="low",
                        proposed_rule=f"Apply strip() to non-null values in {column}.",
                    )
                )
            normalized = text.str.casefold()
            if text.nunique() > normalized.nunique():
                findings.append(
                    _finding(
                        name=f"Capitalization variants in {column}",
                        evidence=(
                            "Values differing only by capitalization occur in the same column."
                        ),
                        affected=int(text.duplicated(keep=False).sum()),
                        rows=rows,
                        risk="Category counts may be split across case variants.",
                        solution=(
                            "Review the variants and approve a canonical label before harmonizing."
                        ),
                        priority="low",
                        proposed_rule=(
                            f"Do not alter {column} until category variants are reviewed."
                        ),
                    )
                )

    duplicate_count = int(frame.duplicated().sum())
    if duplicate_count:
        findings.append(
            _finding(
                name="Exact duplicate rows",
                evidence=(
                    f"{duplicate_count} rows repeat an earlier complete row "
                    f"({frame.duplicated(keep=False).sum()} rows belong to duplicate groups)."
                ),
                affected=duplicate_count,
                rows=rows,
                risk=(
                    "Frequency-based counts may be inflated; identical rows "
                    "are not proof of the same student."
                ),
                solution=(
                    "Check source provenance and deduplication rules; retain "
                    "rows until identity is established."
                ),
                priority="high",
                proposed_rule=(
                    "Preserve duplicates; do not remove records without a reliable student key."
                ),
            )
        )

    for column in frame.select_dtypes(include="number").columns:
        values = frame[column].dropna()
        if len(values) < 4:
            continue
        q1, q3 = values.quantile([0.25, 0.75])
        spread = q3 - q1
        if spread == 0:
            continue
        outlier_count = int(((values < q1 - 1.5 * spread) | (values > q3 + 1.5 * spread)).sum())
        if outlier_count:
            findings.append(
                _finding(
                    name=f"Statistical outliers in {column}",
                    evidence=(
                        f"{outlier_count} values fall outside the Tukey 1.5×IQR fences "
                        f"({q1 - 1.5 * spread:g} to {q3 + 1.5 * spread:g})."
                    ),
                    affected=outlier_count,
                    rows=rows,
                    risk=(
                        "Extreme values can influence some summaries; "
                        "statistical outliers are not necessarily errors."
                    ),
                    solution=(
                        "Inspect against domain references; report robust "
                        "statistics when appropriate."
                    ),
                    priority="low",
                    proposed_rule=(
                        f"Retain {column}; do not cap or delete values based only on the IQR rule."
                    ),
                )
            )

    return findings


def quality_dimensions() -> list[dict[str, str]]:
    """State which quality dimensions can be assessed from this file alone."""
    return [
        {
            "dimension": "Completeness",
            "status": "assessed",
            "evidence": "Null counts are computed per column.",
        },
        {
            "dimension": "Uniqueness",
            "status": "partially assessed",
            "evidence": (
                "Exact full-row duplicates are counted; no student identifier is available."
            ),
        },
        {
            "dimension": "Validity",
            "status": "partially assessed",
            "evidence": (
                "Types, observed ranges, and distributions are profiled; "
                "no complete official schema was supplied."
            ),
        },
        {
            "dimension": "Consistency",
            "status": "partially assessed",
            "evidence": (
                "Whitespace and case variants are checked; cross-field "
                "business rules are unavailable."
            ),
        },
        {
            "dimension": "Accuracy",
            "status": "not verifiable",
            "evidence": "No authoritative reference records were supplied.",
        },
        {
            "dimension": "Representativeness",
            "status": "not verifiable",
            "evidence": (
                "The CSV alone does not establish sampling design or population coverage."
            ),
        },
        {
            "dimension": "Integrity",
            "status": "partially assessed",
            "evidence": (
                "Structural and numeric checks are possible; external "
                "constraints were not supplied."
            ),
        },
    ]
