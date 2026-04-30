"""Household Budget Survey (HBS/ENCDM/HIECS/HEIS) adapter."""

from pathlib import Path

import pandas as pd

from ..indicators.computations import (
    compute_income_deciles,
    compute_spending_by_category,
)
from ..utils.disclosure import apply_disclosure
from .base import BaseAdapter

# Default column name mappings — override per-country in subclasses if needed
_DEFAULT_COL_MAP = {
    "income": "hh_income",
    "total_exp": "hh_total_exp",
    "weight": "hhweight",
    "region": "region",
    "urban_rural": "milieu",
    "categories": {
        "food": "exp_food",
        "housing": "exp_housing",
        "clothing": "exp_clothing",
        "health": "exp_health",
        "education": "exp_education",
        "transport": "exp_transport",
        "communication": "exp_communication",
        "recreation": "exp_recreation",
        "other": "exp_other",
    },
}


class HBSAdapter(BaseAdapter):
    """
    Ingest a Household Budget Survey SPSS file and compute:
    - Income deciles
    - Spending shares by category
    - Regional breakdowns of both
    """

    def __init__(
        self,
        country: str,
        year: int,
        source_dataset_id: str,
        col_map: dict | None = None,
    ) -> None:
        super().__init__(country, year, source_dataset_id)
        self.col_map = col_map or _DEFAULT_COL_MAP

    def ingest(self, raw_path: Path) -> pd.DataFrame:
        df = self._load(raw_path)
        frames: list[pd.DataFrame] = []

        # Income deciles — total
        if self.col_map["income"] in df.columns:
            frames.append(
                compute_income_deciles(
                    df,
                    country=self.country,
                    year=self.year,
                    source_dataset_id=self.source_dataset_id,
                    income_col=self.col_map["income"],
                    weight_col=self.col_map["weight"],
                )
            )

        # Spending shares — total
        if self.col_map["total_exp"] in df.columns:
            frames.append(
                compute_spending_by_category(
                    df,
                    country=self.country,
                    year=self.year,
                    source_dataset_id=self.source_dataset_id,
                    category_cols=self.col_map["categories"],
                    total_exp_col=self.col_map["total_exp"],
                    weight_col=self.col_map["weight"],
                )
            )

        # Regional breakdown of spending
        region_col = self.col_map.get("region")
        if region_col and region_col in df.columns and self.col_map["total_exp"] in df.columns:
            for region_val in df[region_col].dropna().unique():
                sub = df[df[region_col] == region_val].copy()
                sub_result = compute_spending_by_category(
                    sub,
                    country=self.country,
                    year=self.year,
                    source_dataset_id=self.source_dataset_id,
                    category_cols=self.col_map["categories"],
                    total_exp_col=self.col_map["total_exp"],
                    weight_col=self.col_map["weight"],
                )
                if not sub_result.empty:
                    sub_result["segment_dim"] = f"region_{sub_result['segment_dim']}"
                    sub_result["segment_value"] = f"{region_val}_{sub_result['segment_value']}"
                    frames.append(sub_result)

        if not frames:
            return pd.DataFrame()

        result = pd.concat(frames, ignore_index=True)
        return self.validate(result)

    def _load(self, raw_path: Path) -> pd.DataFrame:
        suffix = raw_path.suffix.lower()
        if suffix == ".sav":
            import pyreadstat

            df, _ = pyreadstat.read_sav(str(raw_path))
            return df
        if suffix in (".csv", ".csv.gz"):
            return pd.read_csv(raw_path)
        if suffix in (".dta",):
            return pd.read_stata(raw_path)
        raise ValueError(f"Unsupported file format: {suffix}")
