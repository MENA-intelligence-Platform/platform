"""Disclosure control — suppress cells below minimum sample size threshold."""

import pandas as pd

DEFAULT_MIN_N = 30


def apply_disclosure(df: pd.DataFrame, min_n: int = DEFAULT_MIN_N) -> pd.DataFrame:
    """
    Null out `value` for any row where sample_size < min_n.
    Must be called by every adapter before returning data.
    """
    if "sample_size" not in df.columns or "value" not in df.columns:
        raise ValueError("DataFrame must have 'sample_size' and 'value' columns")

    result = df.copy()
    mask = result["sample_size"].notna() & (result["sample_size"] < min_n)
    result.loc[mask, "value"] = None
    return result
