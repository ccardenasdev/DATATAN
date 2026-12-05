import hashlib
import json

import pandas as pd
import pytest

from reports.analysis import load_validated_data


def test_load_validated_data_requires_matching_audit_hash(tmp_path):
    data_path = tmp_path / "processed.parquet"
    audit_path = tmp_path / "audit.json"
    pd.DataFrame({"punt_global": [250]}).to_parquet(data_path, index=False)
    digest = hashlib.sha256(data_path.read_bytes()).hexdigest()
    audit_path.write_text(
        json.dumps(
            {
                "processed_file": data_path.name,
                "processed_sha256": digest,
                "validation": [{"severity": "INFO", "check": "row_count"}],
            }
        ),
        encoding="utf-8",
    )

    frame = load_validated_data(data_path, audit_path)

    assert frame["punt_global"].tolist() == [250]


def test_load_validated_data_rejects_processed_file_changed_after_validation(tmp_path):
    data_path = tmp_path / "processed.parquet"
    audit_path = tmp_path / "audit.json"
    pd.DataFrame({"punt_global": [250]}).to_parquet(data_path, index=False)
    audit_path.write_text(
        json.dumps(
            {
                "processed_file": data_path.name,
                "processed_sha256": "stale-hash",
                "validation": [{"severity": "INFO", "check": "row_count"}],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="does not match"):
        load_validated_data(data_path, audit_path)
