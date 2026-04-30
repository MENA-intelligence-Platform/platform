"""Abstract base class for all dataset adapters."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class BaseAdapter(ABC):
    """
    Ingests a raw survey file and returns a DataFrame in canonical schema.

    Canonical columns:
        country, year, indicator_code, segment_dim, segment_value,
        value, weight, sample_size
    """

    REQUIRED_COLUMNS = frozenset(
        ["country", "year", "indicator_code", "segment_dim", "segment_value", "value", "weight", "sample_size"]
    )

    def __init__(self, country: str, year: int, source_dataset_id: str) -> None:
        self.country = country
        self.year = year
        self.source_dataset_id = source_dataset_id

    @abstractmethod
    def ingest(self, raw_path: Path) -> pd.DataFrame:
        """
        Read raw_path, compute indicators, return canonical DataFrame.
        Must call apply_disclosure() before returning.
        """
        ...

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = self.REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Adapter output missing columns: {missing}")
        return df
