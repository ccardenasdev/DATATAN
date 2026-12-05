"""Approved, lossless transformations for the Saber 11 dataset."""

import pandas as pd


def transform_data(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Return analysis-ready data without deriving unsupported categories."""
    # No derived fields are added until a documented analysis requirement exists.
    return frame.copy(), []
