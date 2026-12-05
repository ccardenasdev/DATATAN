import pandas as pd

from transform.cleaning import clean_data


def test_clean_data_uses_nullable_integer_without_dropping_missing_values():
    frame = pd.DataFrame({"estu_edad": [16.0, None], "punt_ingles": [70.0, 55.0]})

    cleaned, transformations = clean_data(frame)

    assert str(cleaned["estu_edad"].dtype) == "Int64"
    assert cleaned["estu_edad"].iloc[0] == 16
    assert pd.isna(cleaned["estu_edad"].iloc[1])
    assert str(cleaned["punt_ingles"].dtype) == "Int64"
    assert len(cleaned) == len(frame)
    assert len(transformations) == 2


def test_clean_data_does_not_round_fractional_values():
    frame = pd.DataFrame({"punt_ingles": [55.5, 60.0]})

    cleaned, transformations = clean_data(frame)

    assert cleaned["punt_ingles"].iloc[0] == 55.5
    assert cleaned["punt_ingles"].dtype == "float64"
    assert transformations == []
