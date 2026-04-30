"""Global Findex adapter (World Bank financial inclusion survey)."""

from pathlib import Path

import pandas as pd

from ..indicators.computations import (
    compute_banking_access,
    compute_mobile_money_usage,
)
from .base import BaseAdapter

# Standard Findex 2021 column names
_DEFAULT_COL_MAP = {
    "has_account": "account",       # q1: 1=yes, 0=no
    "mobile_money": "fin17a",       # used mobile money in past year
    "digital_payment": "fin3",      # made/received digital payment
    "weight": "wgt",
    "gender": "female",             # 1=female, 0=male
    "income_quintile": "inc_q",     # 1-5
    "age": "age",
    "country_code": "economycode",  # ISO2
}


class FindexAdapter(BaseAdapter):
    """
    Ingest a Findex CSV/Stata file (already filtered to target country) and compute:
    - Banking access rate (total + by gender + by income quintile)
    - Mobile money usage rate (total + by gender)
    """

    def __init__(
        self,
        country: str,
        year: int,
        source_dataset_id: str,
        col_map: dict | None = None,
        country_filter: str | None = None,
    ) -> None:
        super().__init__(country, year, source_dataset_id)
        self.col_map = col_map or _DEFAULT_COL_MAP
        self.country_filter = country_filter  # ISO2 code to filter if multi-country file

    def ingest(self, raw_path: Path) -> pd.DataFrame:
        df = self._load(raw_path)

        if self.country_filter and self.col_map["country_code"] in df.columns:
            df = df[df[self.col_map["country_code"]].str.upper() == self.country_filter.upper()]

        frames: list[pd.DataFrame] = []

        if self.col_map["has_account"] in df.columns:
            frames.append(
                compute_banking_access(
                    df,
                    country=self.country,
                    year=self.year,
                    source_dataset_id=self.source_dataset_id,
                    has_account_col=self.col_map["has_account"],
                    weight_col=self.col_map["weight"],
                    gender_col=self.col_map.get("gender"),
                    income_quintile_col=self.col_map.get("income_quintile"),
                )
            )

        if self.col_map["mobile_money"] in df.columns:
            frames.append(
                compute_mobile_money_usage(
                    df,
                    country=self.country,
                    year=self.year,
                    source_dataset_id=self.source_dataset_id,
                    mobile_money_col=self.col_map["mobile_money"],
                    weight_col=self.col_map["weight"],
                    gender_col=self.col_map.get("gender"),
                )
            )

        if not frames:
            return pd.DataFrame()

        result = pd.concat(frames, ignore_index=True)
        return self.validate(result)

    def _load(self, raw_path: Path) -> pd.DataFrame:
        suffix = raw_path.suffix.lower()
        if suffix in (".csv", ".csv.gz"):
            return pd.read_csv(raw_path)
        if suffix == ".dta":
            return pd.read_stata(raw_path)
        if suffix == ".sav":
            import pyreadstat

            df, _ = pyreadstat.read_sav(str(raw_path))
            return df
        raise ValueError(f"Unsupported file format: {suffix}")
