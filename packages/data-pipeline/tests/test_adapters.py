"""Tests for adapter ingest() using synthetic in-memory data."""

import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from data_pipeline.adapters.findex import FindexAdapter
from data_pipeline.adapters.hbs import HBSAdapter
from data_pipeline.adapters.lfs import LFSAdapter

_N = 300


def _make_hbs_csv(tmp_path: Path) -> Path:
    rng = np.random.default_rng(0)
    df = pd.DataFrame(
        {
            "hh_income": rng.lognormal(8.5, 0.8, _N),
            "hh_total_exp": rng.lognormal(8.2, 0.7, _N),
            "exp_food": rng.lognormal(7.0, 0.5, _N),
            "exp_housing": rng.lognormal(6.8, 0.5, _N),
            "exp_health": rng.lognormal(6.0, 0.6, _N),
            "exp_education": rng.lognormal(5.8, 0.7, _N),
            "exp_transport": rng.lognormal(6.2, 0.5, _N),
            "exp_clothing": rng.lognormal(5.5, 0.6, _N),
            "exp_communication": rng.lognormal(5.3, 0.5, _N),
            "exp_recreation": rng.lognormal(5.0, 0.6, _N),
            "exp_other": rng.lognormal(5.8, 0.7, _N),
            "hhweight": rng.uniform(0.5, 2.0, _N),
            "region": rng.choice(["tunis", "sfax", "sousse"], _N),
        }
    )
    p = tmp_path / "hbs.csv"
    df.to_csv(p, index=False)
    return p


def _make_lfs_csv(tmp_path: Path) -> Path:
    rng = np.random.default_rng(1)
    df = pd.DataFrame(
        {
            "employed": rng.choice([0, 1], _N, p=[0.15, 0.85]),
            "in_lf": rng.choice([0, 1], _N, p=[0.25, 0.75]),
            "sex": rng.choice(["male", "female"], _N),
            "age": rng.integers(15, 65, _N),
            "pweight": rng.uniform(0.5, 2.0, _N),
        }
    )
    p = tmp_path / "lfs.csv"
    df.to_csv(p, index=False)
    return p


def _make_findex_csv(tmp_path: Path) -> Path:
    rng = np.random.default_rng(2)
    df = pd.DataFrame(
        {
            "account": rng.choice([0, 1], _N, p=[0.4, 0.6]),
            "fin17a": rng.choice([0, 1], _N, p=[0.7, 0.3]),
            "female": rng.choice([0, 1], _N),
            "inc_q": rng.choice([1, 2, 3, 4, 5], _N),
            "wgt": rng.uniform(0.5, 2.0, _N),
            "economycode": ["TN"] * _N,
        }
    )
    p = tmp_path / "findex.csv"
    df.to_csv(p, index=False)
    return p


def test_hbs_adapter_produces_canonical_schema(tmp_path):
    p = _make_hbs_csv(tmp_path)
    adapter = HBSAdapter(country="tn", year=2021, source_dataset_id="tn_hbs_2021")
    result = adapter.ingest(p)
    assert not result.empty
    for col in ["country", "year", "indicator_code", "segment_dim", "segment_value", "value", "weight", "sample_size"]:
        assert col in result.columns


def test_hbs_adapter_all_rows_correct_country(tmp_path):
    p = _make_hbs_csv(tmp_path)
    adapter = HBSAdapter(country="tn", year=2021, source_dataset_id="tn_hbs_2021")
    result = adapter.ingest(p)
    assert (result["country"] == "tn").all()


def test_lfs_adapter_produces_canonical_schema(tmp_path):
    p = _make_lfs_csv(tmp_path)
    adapter = LFSAdapter(country="tn", year=2022, source_dataset_id="tn_lfs_2022")
    result = adapter.ingest(p)
    assert not result.empty
    assert "employment_rate" in result["indicator_code"].values or "lfp_rate" in result["indicator_code"].values


def test_findex_adapter_filters_by_country(tmp_path):
    p = _make_findex_csv(tmp_path)
    adapter = FindexAdapter(
        country="tn", year=2021, source_dataset_id="tn_findex_2021",
        country_filter="TN",
    )
    result = adapter.ingest(p)
    assert not result.empty
    assert (result["country"] == "tn").all()


def test_findex_adapter_banking_access_present(tmp_path):
    p = _make_findex_csv(tmp_path)
    adapter = FindexAdapter(country="tn", year=2021, source_dataset_id="tn_findex_2021")
    result = adapter.ingest(p)
    assert "banking_access_rate" in result["indicator_code"].values
