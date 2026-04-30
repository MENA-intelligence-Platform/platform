"""Labour Force Survey (LFS) adapter."""

from pathlib import Path

import pandas as pd

from ..indicators.computations import (
    compute_employment_rate,
    compute_lfp_by_gender_age,
)
from .base import BaseAdapter

_DEFAULT_COL_MAP = {
    "employed": "employed",         # 1=employed, 0=unemployed
    "in_labor_force": "in_lf",      # 1=in LF, 0=inactive
    "weight": "pweight",
    "age": "age",
    "gender": "sex",                 # 1=male, 2=female (or 'm'/'f')
    "sector": "sector",
    "informal": "informal",          # 1=informal
}


class LFSAdapter(BaseAdapter):
    """
    Ingest a Labour Force Survey SPSS file and compute:
    - Employment rate (total + by gender + by age group)
    - Labour force participation rate (by gender × age group)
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

        if self.col_map["employed"] in df.columns:
            frames.append(
                compute_employment_rate(
                    df,
                    country=self.country,
                    year=self.year,
                    source_dataset_id=self.source_dataset_id,
                    employed_col=self.col_map["employed"],
                    weight_col=self.col_map["weight"],
                    age_col=self.col_map.get("age"),
                    gender_col=self.col_map.get("gender"),
                )
            )

        if (
            self.col_map["in_labor_force"] in df.columns
            and self.col_map["gender"] in df.columns
            and self.col_map.get("age") in df.columns
        ):
            frames.append(
                compute_lfp_by_gender_age(
                    df,
                    country=self.country,
                    year=self.year,
                    source_dataset_id=self.source_dataset_id,
                    in_lf_col=self.col_map["in_labor_force"],
                    weight_col=self.col_map["weight"],
                    gender_col=self.col_map["gender"],
                    age_col=self.col_map["age"],
                )
            )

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
        if suffix == ".dta":
            return pd.read_stata(raw_path)
        raise ValueError(f"Unsupported file format: {suffix}")
