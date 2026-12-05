"""Field-specific type cleanup justified by the observed dataset."""

import pandas as pd

INTEGER_FIELDS = ("estu_edad", "punt_ingles")


def clean_data(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Represent integral numeric fields with nullable integer dtypes."""
    result = frame.copy()
    transformations: list[str] = []
    for column in INTEGER_FIELDS:
        if column not in result.columns:
            continue
        numeric = pd.to_numeric(result[column], errors="coerce")
        observed = numeric.dropna()
        if not observed.empty and not observed.mod(1).eq(0).all():
            continue
        if not pd.api.types.is_integer_dtype(result[column].dtype):
            result[column] = numeric.astype("Int64")
            transformations.append(
                f"Converted {column} to nullable Int64; retained missing values."
            )
    return result, transformations
