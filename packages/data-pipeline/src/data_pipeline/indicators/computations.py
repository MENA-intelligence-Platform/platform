"""
Weighted indicator computations.

All functions:
- Accept a household/person-level DataFrame with a weight column
- Return a DataFrame in canonical schema (indicator_code, segment_dim, segment_value, value, weight, sample_size)
- Call apply_disclosure() before returning
"""

from typing import Optional

import numpy as np
import pandas as pd

from ..utils.disclosure import apply_disclosure

_TOTAL = "total"


def _weighted_mean(
    values: pd.Series,
    weights: pd.Series,
) -> float:
    """Weighted mean, handles NaN gracefully."""
    mask = values.notna() & weights.notna()
    if mask.sum() == 0:
        return float("nan")
    w = weights[mask]
    v = values[mask]
    return float((v * w).sum() / w.sum())


def _build_row(
    country: str,
    year: int,
    indicator_code: str,
    segment_dim: str,
    segment_value: str,
    value: float,
    weight: float,
    sample_size: int,
    source_dataset_id: str,
) -> dict[str, object]:
    return {
        "country": country,
        "year": year,
        "indicator_code": indicator_code,
        "segment_dim": segment_dim,
        "segment_value": str(segment_value),
        "value": value,
        "weight": weight,
        "sample_size": sample_size,
        "source_dataset_id": source_dataset_id,
    }


def compute_income_deciles(
    df: pd.DataFrame,
    *,
    country: str,
    year: int,
    source_dataset_id: str,
    income_col: str,
    weight_col: str,
    min_n: int = 30,
) -> pd.DataFrame:
    """Compute weighted income decile shares."""
    rows = []
    clean = df[[income_col, weight_col]].dropna()
    if len(clean) == 0:
        return pd.DataFrame()

    quantiles = np.average(
        np.searchsorted(
            np.sort(clean[income_col].values),
            clean[income_col].values,
        )
        / len(clean),
        weights=clean[weight_col].values,
    )

    # Weighted decile breakpoints
    sorted_idx = clean[income_col].argsort()
    sorted_income = clean[income_col].iloc[sorted_idx].values
    sorted_weight = clean[weight_col].iloc[sorted_idx].values
    cumulative_weight = sorted_weight.cumsum()
    total_weight = cumulative_weight[-1]

    for decile in range(1, 11):
        threshold_low = total_weight * (decile - 1) / 10
        threshold_high = total_weight * decile / 10
        mask = (cumulative_weight > threshold_low) & (cumulative_weight <= threshold_high)
        n = int(mask.sum())
        if n == 0:
            continue
        mean_income = float(np.average(sorted_income[mask], weights=sorted_weight[mask]))
        total_w = float(sorted_weight[mask].sum())
        rows.append(
            _build_row(
                country, year, "income_decile_mean",
                "decile", str(decile),
                mean_income, total_w, n, source_dataset_id,
            )
        )

    result = pd.DataFrame(rows)
    return apply_disclosure(result, min_n=min_n)


def compute_employment_rate(
    df: pd.DataFrame,
    *,
    country: str,
    year: int,
    source_dataset_id: str,
    employed_col: str,
    weight_col: str,
    age_col: Optional[str] = None,
    gender_col: Optional[str] = None,
    min_n: int = 30,
) -> pd.DataFrame:
    """Compute weighted employment rate — total + by gender + by age group."""
    rows = []

    def _rate(sub: pd.DataFrame, dim: str, val: str) -> None:
        clean = sub[[employed_col, weight_col]].dropna()
        n = len(clean)
        if n == 0:
            return
        rate = _weighted_mean(clean[employed_col].astype(float), clean[weight_col])
        rows.append(
            _build_row(country, year, "employment_rate", dim, val, rate, float(clean[weight_col].sum()), n, source_dataset_id)
        )

    _rate(df, _TOTAL, _TOTAL)

    if gender_col and gender_col in df.columns:
        for gender_val in df[gender_col].dropna().unique():
            _rate(df[df[gender_col] == gender_val], "gender", str(gender_val))

    if age_col and age_col in df.columns:
        bins = [15, 25, 35, 45, 55, 65, 100]
        labels = ["15-24", "25-34", "35-44", "45-54", "55-64", "65+"]
        df = df.copy()
        df["_age_group"] = pd.cut(df[age_col], bins=bins, labels=labels, right=False)
        for grp in labels:
            _rate(df[df["_age_group"] == grp], "age_group", grp)

    result = pd.DataFrame(rows)
    return apply_disclosure(result, min_n=min_n)


def compute_lfp_by_gender_age(
    df: pd.DataFrame,
    *,
    country: str,
    year: int,
    source_dataset_id: str,
    in_lf_col: str,
    weight_col: str,
    gender_col: str,
    age_col: str,
    min_n: int = 30,
) -> pd.DataFrame:
    """Labor force participation rate by gender and age group."""
    rows = []
    bins = [15, 25, 35, 45, 55, 65, 100]
    labels = ["15-24", "25-34", "35-44", "45-54", "55-64", "65+"]
    df = df.copy()
    df["_age_group"] = pd.cut(df[age_col], bins=bins, labels=labels, right=False)

    for gender_val in df[gender_col].dropna().unique():
        for grp in labels:
            sub = df[(df[gender_col] == gender_val) & (df["_age_group"] == grp)]
            clean = sub[[in_lf_col, weight_col]].dropna()
            n = len(clean)
            if n == 0:
                continue
            rate = _weighted_mean(clean[in_lf_col].astype(float), clean[weight_col])
            rows.append(
                _build_row(
                    country, year, "lfp_rate",
                    f"gender_age", f"{gender_val}_{grp}",
                    rate, float(clean[weight_col].sum()), n, source_dataset_id,
                )
            )

    result = pd.DataFrame(rows)
    return apply_disclosure(result, min_n=min_n)


def compute_banking_access(
    df: pd.DataFrame,
    *,
    country: str,
    year: int,
    source_dataset_id: str,
    has_account_col: str,
    weight_col: str,
    gender_col: Optional[str] = None,
    income_quintile_col: Optional[str] = None,
    min_n: int = 30,
) -> pd.DataFrame:
    """Financial account ownership rate — total + by gender + by income quintile."""
    rows = []

    def _rate(sub: pd.DataFrame, dim: str, val: str) -> None:
        clean = sub[[has_account_col, weight_col]].dropna()
        n = len(clean)
        if n == 0:
            return
        rate = _weighted_mean(clean[has_account_col].astype(float), clean[weight_col])
        rows.append(
            _build_row(country, year, "banking_access_rate", dim, val, rate, float(clean[weight_col].sum()), n, source_dataset_id)
        )

    _rate(df, _TOTAL, _TOTAL)

    if gender_col and gender_col in df.columns:
        for gv in df[gender_col].dropna().unique():
            _rate(df[df[gender_col] == gv], "gender", str(gv))

    if income_quintile_col and income_quintile_col in df.columns:
        for q in sorted(df[income_quintile_col].dropna().unique()):
            _rate(df[df[income_quintile_col] == q], "income_quintile", str(q))

    result = pd.DataFrame(rows)
    return apply_disclosure(result, min_n=min_n)


def compute_mobile_money_usage(
    df: pd.DataFrame,
    *,
    country: str,
    year: int,
    source_dataset_id: str,
    mobile_money_col: str,
    weight_col: str,
    gender_col: Optional[str] = None,
    min_n: int = 30,
) -> pd.DataFrame:
    """Mobile money usage rate — total + by gender."""
    rows = []

    def _rate(sub: pd.DataFrame, dim: str, val: str) -> None:
        clean = sub[[mobile_money_col, weight_col]].dropna()
        n = len(clean)
        if n == 0:
            return
        rate = _weighted_mean(clean[mobile_money_col].astype(float), clean[weight_col])
        rows.append(
            _build_row(country, year, "mobile_money_usage_rate", dim, val, rate, float(clean[weight_col].sum()), n, source_dataset_id)
        )

    _rate(df, _TOTAL, _TOTAL)

    if gender_col and gender_col in df.columns:
        for gv in df[gender_col].dropna().unique():
            _rate(df[df[gender_col] == gv], "gender", str(gv))

    result = pd.DataFrame(rows)
    return apply_disclosure(result, min_n=min_n)


def compute_spending_by_category(
    df: pd.DataFrame,
    *,
    country: str,
    year: int,
    source_dataset_id: str,
    category_cols: dict[str, str],  # {"food": "exp_food", "housing": "exp_housing", ...}
    total_exp_col: str,
    weight_col: str,
    min_n: int = 30,
) -> pd.DataFrame:
    """
    Spending share per category as % of total household expenditure.
    category_cols: mapping of category name → column name in df.
    """
    rows = []
    clean_base = df[[total_exp_col, weight_col]].dropna()

    for cat_name, cat_col in category_cols.items():
        if cat_col not in df.columns:
            continue
        sub = df[[cat_col, total_exp_col, weight_col]].dropna()
        n = len(sub)
        if n == 0:
            continue
        share = _weighted_mean(sub[cat_col] / sub[total_exp_col], sub[weight_col])
        rows.append(
            _build_row(
                country, year, "spending_share",
                "category", cat_name,
                share, float(sub[weight_col].sum()), n, source_dataset_id,
            )
        )

    result = pd.DataFrame(rows)
    return apply_disclosure(result, min_n=min_n)
