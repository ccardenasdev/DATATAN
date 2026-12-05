import pandas as pd

from profiling.data_quality import assess_data_quality
from profiling.exploration import profile_dataset


def test_profile_reports_duplicates_and_missing_values_without_mutating_data(tmp_path):
    frame = pd.DataFrame({"score": [10, 10, None], "category": ["A", "A", "B"]})
    before = frame.copy(deep=True)

    summary, columns = profile_dataset(
        frame,
        tmp_path / "source.csv",
        {"encoding": "utf-8-sig", "delimiter": ","},
    )
    findings = assess_data_quality(frame)

    assert summary["rows"] == 3
    assert summary["exact_duplicate_rows"] == 1
    assert columns.loc[columns["column"] == "score", "missing_count"].iloc[0] == 1
    assert any(item["finding"] == "Exact duplicate rows" for item in findings)
    pd.testing.assert_frame_equal(frame, before)
