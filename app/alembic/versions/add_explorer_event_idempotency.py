"""Add idempotent journal columns to trial_events

Revision ID: add_explorer_event_idempotency
Revises: add_session_screening_and_form_order
Create Date: 2026-10-28
"""

import sqlalchemy as sa
from alembic import op

from app.alembic.idempotent import add_column, create_unique_constraint

revision = "add_explorer_event_idempotency"
down_revision = "add_session_screening_and_form_order"
branch_labels = None
depends_on = None


def upgrade() -> None:
    add_column("trial_events", sa.Column("event_id", sa.String(36), nullable=True))
    add_column("trial_events", sa.Column("seq_no", sa.Integer(), nullable=True))
    add_column("trial_events", sa.Column("payload_sha256", sa.String(64), nullable=True))
    create_unique_constraint(
        "uq_trial_events_session_seq", "trial_events", ["participant_session_id", "seq_no"]
    )
    create_unique_constraint(
        "uq_trial_events_session_event", "trial_events", ["participant_session_id", "event_id"]
    )


def downgrade() -> None:
    with op.batch_alter_table("trial_events") as batch:
        batch.drop_constraint("uq_trial_events_session_event", type_="unique")
        batch.drop_constraint("uq_trial_events_session_seq", type_="unique")
        batch.drop_column("payload_sha256")
        batch.drop_column("seq_no")
        batch.drop_column("event_id")
