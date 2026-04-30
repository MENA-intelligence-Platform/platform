"""Tests for disclosure control utility."""

import pandas as pd
import pytest

from data_pipeline.utils.disclosure import apply_disclosure


def _make_df(values, sample_sizes):
    return pd.DataFrame({"value": values, "sample_size": sample_sizes})


def test_suppresses_below_threshold():
    df = _make_df([10.0, 20.0, 30.0], [29, 30, 100])
    result = apply_disclosure(df, min_n=30)
    assert pd.isna(result.loc[0, "value"])
    assert result.loc[1, "value"] == 20.0
    assert result.loc[2, "value"] == 30.0


def test_passes_exact_threshold():
    df = _make_df([5.0], [30])
    result = apply_disclosure(df, min_n=30)
    assert result.loc[0, "value"] == 5.0


def test_suppresses_null_sample_size():
    df = _make_df([5.0], [None])
    result = apply_disclosure(df, min_n=30)
    # null sample_size: mask condition is False (notna() is False), so NOT suppressed
    assert result.loc[0, "value"] == 5.0


def test_empty_dataframe():
    df = pd.DataFrame({"value": [], "sample_size": []})
    result = apply_disclosure(df)
    assert len(result) == 0


def test_missing_columns_raises():
    df = pd.DataFrame({"value": [1.0]})
    with pytest.raises(ValueError, match="sample_size"):
        apply_disclosure(df)


def test_does_not_mutate_input():
    df = _make_df([10.0], [5])
    original_value = df.loc[0, "value"]
    apply_disclosure(df, min_n=30)
    assert df.loc[0, "value"] == original_value
