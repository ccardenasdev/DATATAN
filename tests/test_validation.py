import pandas as pd

from transform.validation import has_critical_errors, validate_data


def valid_frame():
    return pd.DataFrame(
        {
            "estu_edad": pd.Series([16, 17], dtype="Int64"),
            "punt_ingles": pd.Series([70, 60], dtype="Int64"),
            "punt_matematicas": [65, 50],
            "punt_sociales_ciudadanas": [60, 55],
            "punt_c_naturales": [62, 54],
            "punt_lectura_critica": [68, 59],
            "punt_global": [325, 280],
        }
    )


def test_validation_accepts_valid_scores_and_unchanged_row_count():
    results = validate_data(valid_frame(), input_rows=2)

    assert not has_critical_errors(results)
    assert all(result["severity"] != "ERROR" for result in results)


def test_validation_blocks_missing_required_columns():
    results = validate_data(pd.DataFrame({"punt_global": [300]}))

    assert has_critical_errors(results)


def test_validation_reports_out_of_range_score_as_error():
    frame = valid_frame()
    frame.loc[0, "punt_ingles"] = 101

    results = validate_data(frame)

    assert any(
        result["severity"] == "ERROR" and result["check"] == "score_ranges" for result in results
    )
