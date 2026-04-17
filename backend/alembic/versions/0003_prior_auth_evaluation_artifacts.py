"""prior auth evaluation artifacts

Revision ID: 0003_prior_auth_evaluation_artifacts
Revises: 0002_truth_layer_schema
Create Date: 2026-04-16 21:15:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0003_prior_auth_evaluation_artifacts"
down_revision = "0002_truth_layer_schema"
branch_labels = None
depends_on = None


def enum(*values: str, name: str) -> sa.Enum:
    return sa.Enum(*values, name=name, native_enum=False, create_constraint=True)


def upgrade() -> None:
    with op.batch_alter_table("audit_events", recreate="always") as batch_op:
        batch_op.alter_column(
            "event_type",
            existing_type=enum(
                "case_created",
                "case_linked_to_parent",
                "artifact_created",
                "artifact_version_created",
                "review_status_updated",
                name="auditeventtype",
            ),
            type_=enum(
                "case_created",
                "case_linked_to_parent",
                "artifact_created",
                "artifact_version_created",
                "artifact_version_superseded",
                "prior_auth_evaluation_requested",
                "prior_auth_evaluation_ready",
                "prior_auth_evaluation_blocked_missing_evidence",
                "prior_auth_evaluation_escalated",
                "review_status_updated",
                name="auditeventtype",
            ),
            existing_nullable=False,
        )

    op.create_table(
        "prior_auth_readiness_summaries",
        sa.Column("artifact_version_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("policy_snapshot_id", sa.String(length=64), nullable=False),
        sa.Column(
            "outcome",
            enum(
                "ready",
                "blocked_missing_evidence",
                "escalated",
                name="priorauthevaluationoutcome",
            ),
            nullable=False,
        ),
        sa.Column("applicable_criteria_count", sa.Integer(), nullable=False),
        sa.Column("satisfied_criteria_count", sa.Integer(), nullable=False),
        sa.Column("not_applicable_criteria_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["artifact_version_id"], ["artifact_versions.artifact_version_id"]),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.ForeignKeyConstraint(["policy_snapshot_id"], ["policy_snapshots.policy_snapshot_id"]),
        sa.PrimaryKeyConstraint("artifact_version_id"),
    )
    op.create_table(
        "prior_auth_readiness_summary_items",
        sa.Column("prior_auth_readiness_summary_item_id", sa.String(length=64), nullable=False),
        sa.Column("artifact_version_id", sa.String(length=64), nullable=False),
        sa.Column("policy_criterion_id", sa.String(length=64), nullable=False),
        sa.Column("criterion_key", sa.String(length=64), nullable=False),
        sa.Column(
            "criterion_status",
            enum(
                "satisfied",
                "missing_evidence",
                "conflicting_evidence",
                "not_applicable",
                "unresolved",
                name="criterionstatus_prior_auth_readiness_items",
            ),
            nullable=False,
        ),
        sa.Column("rationale_summary", sa.String(length=512), nullable=False),
        sa.Column("evidence_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(
            ["artifact_version_id"],
            ["prior_auth_readiness_summaries.artifact_version_id"],
        ),
        sa.ForeignKeyConstraint(["policy_criterion_id"], ["policy_criteria.policy_criterion_id"]),
        sa.PrimaryKeyConstraint("prior_auth_readiness_summary_item_id"),
        sa.UniqueConstraint(
            "artifact_version_id",
            "policy_criterion_id",
            name="uq_prior_auth_readiness_summary_items_version_criterion",
        ),
    )
    op.create_table(
        "prior_auth_missing_evidence_summaries",
        sa.Column("artifact_version_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("policy_snapshot_id", sa.String(length=64), nullable=False),
        sa.Column(
            "outcome",
            enum(
                "ready",
                "blocked_missing_evidence",
                "escalated",
                name="priorauthevaluationoutcome_missing",
            ),
            nullable=False,
        ),
        sa.Column("blocking_criteria_count", sa.Integer(), nullable=False),
        sa.Column("applicable_criteria_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["artifact_version_id"], ["artifact_versions.artifact_version_id"]),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.ForeignKeyConstraint(["policy_snapshot_id"], ["policy_snapshots.policy_snapshot_id"]),
        sa.PrimaryKeyConstraint("artifact_version_id"),
    )
    op.create_table(
        "prior_auth_missing_evidence_summary_items",
        sa.Column("prior_auth_missing_evidence_summary_item_id", sa.String(length=64), nullable=False),
        sa.Column("artifact_version_id", sa.String(length=64), nullable=False),
        sa.Column("policy_criterion_id", sa.String(length=64), nullable=False),
        sa.Column("criterion_key", sa.String(length=64), nullable=False),
        sa.Column(
            "criterion_status",
            enum(
                "satisfied",
                "missing_evidence",
                "conflicting_evidence",
                "not_applicable",
                "unresolved",
                name="criterionstatus_prior_auth_missing_items",
            ),
            nullable=False,
        ),
        sa.Column("rationale_summary", sa.String(length=512), nullable=False),
        sa.Column("requires_escalation", sa.Boolean(), server_default="0", nullable=False),
        sa.Column("evidence_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(
            ["artifact_version_id"],
            ["prior_auth_missing_evidence_summaries.artifact_version_id"],
        ),
        sa.ForeignKeyConstraint(["policy_criterion_id"], ["policy_criteria.policy_criterion_id"]),
        sa.PrimaryKeyConstraint("prior_auth_missing_evidence_summary_item_id"),
        sa.UniqueConstraint(
            "artifact_version_id",
            "policy_criterion_id",
            name="uq_prior_auth_missing_evidence_summary_items_version_criterion",
        ),
    )


def downgrade() -> None:
    op.drop_table("prior_auth_missing_evidence_summary_items")
    op.drop_table("prior_auth_missing_evidence_summaries")
    op.drop_table("prior_auth_readiness_summary_items")
    op.drop_table("prior_auth_readiness_summaries")

    with op.batch_alter_table("audit_events", recreate="always") as batch_op:
        batch_op.alter_column(
            "event_type",
            existing_type=enum(
                "case_created",
                "case_linked_to_parent",
                "artifact_created",
                "artifact_version_created",
                "artifact_version_superseded",
                "prior_auth_evaluation_requested",
                "prior_auth_evaluation_ready",
                "prior_auth_evaluation_blocked_missing_evidence",
                "prior_auth_evaluation_escalated",
                "review_status_updated",
                name="auditeventtype",
            ),
            type_=enum(
                "case_created",
                "case_linked_to_parent",
                "artifact_created",
                "artifact_version_created",
                "review_status_updated",
                name="auditeventtype",
            ),
            existing_nullable=False,
        )
