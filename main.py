"""Command-line entry point for the Data Tank pipeline."""

import argparse
import hashlib
import json
import logging
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from config.settings import (
    AUDIT_PATH,
    PIPELINE_VERSION,
    PROCESSED_DATA_PATH,
    RAW_DATA_PATH,
    configure_logging,
)
from profiling.exploration import load_dataset
from profiling.profiling_report import generate_profiling_report
from reports.analysis import generate_analysis
from reports.visualization import generate_visualizations
from transform.cleaning import clean_data
from transform.normalization import normalize_dataframe
from transform.transformation import transform_data
from transform.validation import has_critical_errors, validate_data

logger = logging.getLogger(__name__)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_transform(source: Path = RAW_DATA_PATH) -> dict[str, object]:
    """Transform, validate, and atomically publish a Parquet dataset and audit."""
    frame, _ = load_dataset(source)
    input_rows = len(frame)
    transformations: list[str] = []

    frame, applied = normalize_dataframe(frame)
    transformations.extend(applied)
    frame, applied = clean_data(frame)
    transformations.extend(applied)
    frame, applied = transform_data(frame)
    transformations.extend(applied)
    if not transformations:
        transformations.append("No value-level changes were required by approved rules.")

    validation = validate_data(frame, input_rows=input_rows)
    if has_critical_errors(validation):
        raise RuntimeError(
            f"Critical validation errors; processed data was not published: {validation}"
        )

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            suffix=".parquet", prefix="processed-", dir=PROCESSED_DATA_PATH.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        frame.to_parquet(temporary_path, index=False)
        temporary_path.replace(PROCESSED_DATA_PATH)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()

    audit = {
        "source_file": source.name,
        "source_sha256": _sha256(source),
        "processed_sha256": _sha256(PROCESSED_DATA_PATH),
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_records": input_rows,
        "output_records": int(len(frame)),
        "rejected_records": 0,
        "transformations_applied": transformations,
        "validation": validation,
        "pipeline_version": PIPELINE_VERSION,
        "processed_file": PROCESSED_DATA_PATH.name,
    }
    AUDIT_PATH.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Published %s records to %s", len(frame), PROCESSED_DATA_PATH)
    return audit


def run_all(source: Path = RAW_DATA_PATH) -> None:
    """Run profiling first, then transform and report."""
    generate_profiling_report(source)
    run_transform(source)
    generate_analysis()
    generate_visualizations()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Profile, transform, and report on Saber 11 data.")
    parser.add_argument(
        "stage",
        choices=("profile", "transform", "report", "all"),
        help="Pipeline stage to run.",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=RAW_DATA_PATH,
        help="Source CSV path (defaults to data/raw/saber11_medellin_2022.csv).",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    configure_logging()
    if args.stage == "profile":
        generate_profiling_report(args.source)
    elif args.stage == "transform":
        run_transform(args.source)
    elif args.stage == "report":
        generate_analysis()
        generate_visualizations()
    else:
        run_all(args.source)


if __name__ == "__main__":
    main()
