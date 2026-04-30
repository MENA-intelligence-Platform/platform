"""SQLAlchemy 2.0 ORM models — canonical schema for all microdata."""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Source(Base):
    """Bibliographic record for a microdata source."""

    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dataset_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    country: Mapped[str] = mapped_column(String(8), nullable=False, index=True)
    survey_type: Mapped[str] = mapped_column(String(32), nullable=False)
    year_start: Mapped[int] = mapped_column(Integer, nullable=False)
    year_end: Mapped[int] = mapped_column(Integer, nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    access_type: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    datasets: Mapped[list["Dataset"]] = relationship(back_populates="source")


class Dataset(Base):
    """A single ingested data file linked to a source."""

    __tablename__ = "datasets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id"), nullable=False, index=True)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    row_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    ingested_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    source: Mapped["Source"] = relationship(back_populates="datasets")
    variables: Mapped[list["Variable"]] = relationship(back_populates="dataset")


class Variable(Base):
    """DDI-parsed variable metadata from a dataset."""

    __tablename__ = "variables"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    label: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    var_type: Mapped[str] = mapped_column(String(16), nullable=False)
    universe: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    value_labels: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string

    dataset: Mapped["Dataset"] = relationship(back_populates="variables")

    __table_args__ = (UniqueConstraint("dataset_id", "name", name="uq_variable_dataset_name"),)


class Indicator(Base):
    """
    Canonical fact table — one row per (country, year, indicator, segment).

    segment_dim / segment_value encode disaggregations:
      e.g. segment_dim="gender", segment_value="female"
      or   segment_dim="total", segment_value="total"
    """

    __tablename__ = "indicators"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    country: Mapped[str] = mapped_column(String(8), nullable=False, index=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    indicator_code: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    segment_dim: Mapped[str] = mapped_column(String(64), nullable=False)
    segment_value: Mapped[str] = mapped_column(String(128), nullable=False)
    value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # null = suppressed
    weight: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sample_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    source_dataset_id: Mapped[int] = mapped_column(
        ForeignKey("datasets.id"), nullable=False, index=True
    )
    ingested_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "country",
            "year",
            "indicator_code",
            "segment_dim",
            "segment_value",
            "source_dataset_id",
            name="uq_indicator_canonical",
        ),
    )
