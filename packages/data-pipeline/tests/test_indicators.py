"""Tests for indicator computations using synthetic datasets."""

import numpy as np
import pandas as pd
import pytest

from data_pipeline.indicators.computations import (
    compute_banking_access,
    compute_employment_rate,
    compute_income_deciles,
    compute_lfp_by_gender_age,
    compute_mobile_money_usage,
    compute_spending_by_category,
)

_COUNTRY = "tn"
_YEAR = 2021
_SRC = "test_src_001"

np.random.seed(42)


def _synthetic_hbs(n: int = 500) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    return pd.DataFrame(
        {
            "hh_income": rng.lognormal(mean=8.5, sigma=0.8, size=n),
            "hh_total_exp": rng.lognormal(mean=8.2, sigma=0.7, size=n),
            "exp_food": rng.lognormal(mean=7.0, sigma=0.5, size=n),
            "exp_housing": rng.lognormal(mean=6.8, sigma=0.5, size=n),
            "exp_health": rng.lognormal(mean=6.0, sigma=0.6, size=n),
            "exp_education": rng.lognormal(mean=5.8, sigma=0.7, size=n),
            "exp_transport": rng.lognormal(mean=6.2, sigma=0.5, size=n),
            "hhweight": rng.uniform(0.5, 2.0, size=n),
            "region": rng.choice(["tunis", "sfax", "sousse", "gabes"], size=n),
        }
    )


def _synthetic_lfs(n: int = 500) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    return pd.DataFrame(
        {
            "employed": rng.choice([0, 1], size=n, p=[0.15, 0.85]),
            "in_lf": rng.choice([0, 1], size=n, p=[0.25, 0.75]),
            "sex": rng.choice(["male", "female"], size=n),
            "age": rng.integers(15, 65, size=n),
            "pweight": rng.uniform(0.5, 2.0, size=n),
        }
    )


def _synthetic_findex(n: int = 500) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    return pd.DataFrame(
        {
            "account": rng.choice([0, 1], size=n, p=[0.4, 0.6]),
            "fin17a": rng.choice([0, 1], size=n, p=[0.7, 0.3]),
            "female": rng.choice([0, 1], size=n),
            "inc_q": rng.choice([1, 2, 3, 4, 5], size=n),
            "wgt": rng.uniform(0.5, 2.0, size=n),
        }
    )


# ── Income deciles ─────────────────────────────────────────────────────────

def test_income_deciles_returns_10_rows():
    df = _synthetic_hbs()
    result = compute_income_deciles(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        income_col="hh_income", weight_col="hhweight",
    )
    assert len(result) == 10


def test_income_deciles_values_are_positive():
    df = _synthetic_hbs()
    result = compute_income_deciles(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        income_col="hh_income", weight_col="hhweight",
    )
    assert (result["value"].dropna() > 0).all()


def test_income_deciles_increasing():
    df = _synthetic_hbs()
    result = compute_income_deciles(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        income_col="hh_income", weight_col="hhweight",
    )
    values = result["value"].dropna().tolist()
    assert values == sorted(values), "Decile means should be monotonically increasing"


# ── Employment rate ────────────────────────────────────────────────────────

def test_employment_rate_total_between_0_and_1():
    df = _synthetic_lfs()
    result = compute_employment_rate(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        employed_col="employed", weight_col="pweight",
        gender_col="sex", age_col="age",
    )
    total = result[result["segment_dim"] == "total"]["value"].iloc[0]
    assert 0.0 <= total <= 1.0


def test_employment_rate_has_gender_breakdowns():
    df = _synthetic_lfs()
    result = compute_employment_rate(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        employed_col="employed", weight_col="pweight",
        gender_col="sex", age_col="age",
    )
    genders = set(result[result["segment_dim"] == "gender"]["segment_value"].tolist())
    assert "male" in genders and "female" in genders


# ── LFP by gender × age ────────────────────────────────────────────────────

def test_lfp_by_gender_age_rates_between_0_and_1():
    df = _synthetic_lfs()
    result = compute_lfp_by_gender_age(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        in_lf_col="in_lf", weight_col="pweight",
        gender_col="sex", age_col="age",
    )
    rates = result["value"].dropna()
    assert ((rates >= 0) & (rates <= 1)).all()


# ── Banking access ─────────────────────────────────────────────────────────

def test_banking_access_total_between_0_and_1():
    df = _synthetic_findex()
    result = compute_banking_access(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        has_account_col="account", weight_col="wgt",
        gender_col="female", income_quintile_col="inc_q",
    )
    total = result[result["segment_dim"] == "total"]["value"].iloc[0]
    assert 0.0 <= total <= 1.0


def test_banking_access_5_income_quintile_rows():
    df = _synthetic_findex()
    result = compute_banking_access(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        has_account_col="account", weight_col="wgt",
        gender_col="female", income_quintile_col="inc_q",
    )
    quintile_rows = result[result["segment_dim"] == "income_quintile"]
    assert len(quintile_rows) == 5


# ── Mobile money ───────────────────────────────────────────────────────────

def test_mobile_money_total_between_0_and_1():
    df = _synthetic_findex()
    result = compute_mobile_money_usage(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        mobile_money_col="fin17a", weight_col="wgt", gender_col="female",
    )
    total = result[result["segment_dim"] == "total"]["value"].iloc[0]
    assert 0.0 <= total <= 1.0


# ── Spending by category ───────────────────────────────────────────────────

def test_spending_shares_between_0_and_1():
    df = _synthetic_hbs()
    cats = {"food": "exp_food", "housing": "exp_housing", "health": "exp_health"}
    result = compute_spending_by_category(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        category_cols=cats, total_exp_col="hh_total_exp", weight_col="hhweight",
    )
    shares = result["value"].dropna()
    assert ((shares >= 0) & (shares <= 1)).all()


def test_spending_returns_all_categories():
    df = _synthetic_hbs()
    cats = {"food": "exp_food", "housing": "exp_housing", "health": "exp_health"}
    result = compute_spending_by_category(
        df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC,
        category_cols=cats, total_exp_col="hh_total_exp", weight_col="hhweight",
    )
    found = set(result["segment_value"].tolist())
    assert found == set(cats.keys())


# ── Canonical schema columns ───────────────────────────────────────────────

@pytest.mark.parametrize("fn,kwargs,df_fn", [
    (compute_income_deciles, {"income_col": "hh_income", "weight_col": "hhweight"}, _synthetic_hbs),
    (compute_employment_rate, {"employed_col": "employed", "weight_col": "pweight"}, _synthetic_lfs),
    (compute_banking_access, {"has_account_col": "account", "weight_col": "wgt"}, _synthetic_findex),
])
def test_canonical_columns_present(fn, kwargs, df_fn):
    df = df_fn()
    result = fn(df, country=_COUNTRY, year=_YEAR, source_dataset_id=_SRC, **kwargs)
    for col in ["country", "year", "indicator_code", "segment_dim", "segment_value", "value", "sample_size"]:
        assert col in result.columns, f"Missing column: {col}"
