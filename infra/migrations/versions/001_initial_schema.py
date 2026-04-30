"""Initial schema: sources, datasets, variables, indicators.

Revision ID: 001
Revises:
Create Date: 2026-04-29
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dataset_id", sa.String(64), nullable=False, unique=True),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("country", sa.String(8), nullable=False),
        sa.Column("survey_type", sa.String(32), nullable=False),
        sa.Column("year_start", sa.Integer(), nullable=False),
        sa.Column("year_end", sa.Integer(), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("access_type", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("ix_sources_dataset_id", "sources", ["dataset_id"])
    op.create_index("ix_sources_country", "sources", ["country"])

    op.create_table(
        "datasets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("file_path", sa.Text(), nullable=False),
        sa.Column("row_count", sa.BigInteger(), nullable=False),
        sa.Column("ingested_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("ix_datasets_source_id", "datasets", ["source_id"])

    op.create_table(
        "variables",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("datasets.id"), nullable=False),
        sa.Column("name", sa.String(64), nullable=False),
        sa.Column("label", sa.Text(), nullable=True),
        sa.Column("var_type", sa.String(16), nullable=False),
        sa.Column("universe", sa.Text(), nullable=True),
        sa.Column("value_labels", sa.Text(), nullable=True),
        sa.UniqueConstraint("dataset_id", "name", name="uq_variable_dataset_name"),
    )
    op.create_index("ix_variables_dataset_id", "variables", ["dataset_id"])

    op.create_table(
        "indicators",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("country", sa.String(8), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("indicator_code", sa.String(64), nullable=False),
        sa.Column("segment_dim", sa.String(64), nullable=False),
        sa.Column("segment_value", sa.String(128), nullable=False),
        sa.Column("value", sa.Float(), nullable=True),
        sa.Column("weight", sa.Float(), nullable=True),
        sa.Column("sample_size", sa.Integer(), nullable=True),
        sa.Column(
            "source_dataset_id",
            sa.Integer(),
            sa.ForeignKey("datasets.id"),
            nullable=False,
        ),
        sa.Column("ingested_at", sa.DateTime(), server_default=sa.func.now()),
        sa.UniqueConstraint(
            "country", "year", "indicator_code", "segment_dim", "segment_value", "source_dataset_id",
            name="uq_indicator_canonical",
        ),
    )
    op.create_index("ix_indicators_country", "indicators", ["country"])
    op.create_index("ix_indicators_year", "indicators", ["year"])
    op.create_index("ix_indicators_indicator_code", "indicators", ["indicator_code"])
    op.create_index("ix_indicators_source_dataset_id", "indicators", ["source_dataset_id"])


def downgrade() -> None:
    op.drop_table("indicators")
    op.drop_table("variables")
    op.drop_table("datasets")
    op.drop_table("sources")
