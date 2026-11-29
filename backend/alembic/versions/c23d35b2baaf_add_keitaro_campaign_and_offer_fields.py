
"""add keitaro campaign and offer fields

Revision ID: c23d35b2baaf
Revises: 64776b299329
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c23d35b2baaf"
down_revision: Union[str, Sequence[str], None] = "64776b299329"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "campaigns",
        sa.Column("alias", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "campaigns",
        sa.Column("keitaro_geo_stream_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "campaigns",
        sa.Column("keitaro_offers_stream_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "campaigns",
        sa.Column("domain_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "campaigns",
        sa.Column("group_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "campaigns",
        sa.Column("traffic_source_id", sa.Integer(), nullable=True),
    )

    with op.batch_alter_table("campaigns") as batch_op:
        batch_op.create_unique_constraint(
            "uq_campaigns_alias",
            ["alias"],
        )

    op.add_column(
        "offers",
        sa.Column("keitaro_offer_id", sa.Integer(), nullable=True),
    )

    with op.batch_alter_table("offers") as batch_op:
        batch_op.alter_column(
            "url",
            existing_type=sa.String(length=2048),
            nullable=True,
        )


def downgrade() -> None:
    with op.batch_alter_table("offers") as batch_op:
        batch_op.alter_column(
            "url",
            existing_type=sa.String(length=2048),
            nullable=False,
        )

    op.drop_column("offers", "keitaro_offer_id")

    with op.batch_alter_table("campaigns") as batch_op:
        batch_op.drop_constraint(
            "uq_campaigns_alias",
            type_="unique",
        )

    op.drop_column("campaigns", "traffic_source_id")
    op.drop_column("campaigns", "group_id")
    op.drop_column("campaigns", "domain_id")
    op.drop_column("campaigns", "keitaro_offers_stream_id")
    op.drop_column("campaigns", "keitaro_geo_stream_id")
    op.drop_column("campaigns", "alias")
