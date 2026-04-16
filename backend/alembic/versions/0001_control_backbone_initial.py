"""control backbone initial

Revision ID: 0001_control_backbone_initial
Revises:
Create Date: 2026-04-16 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_control_backbone_initial"
down_revision = None
branch_labels = None
depends_on = None


def enum(*values: str, name: str) -> sa.Enum:
    return sa.Enum(*values, name=name, native_enum=False, create_constraint=True)


def upgrade() -> None:
    op.create_table(
        "case_headers",
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("parent_case_id", sa.String(length=64), nullable=True),
        sa.Column("case_type", sa.String(length=64), nullable=False),
        sa.Column(
            "workflow_family",
            enum("prior_auth_preparation", "first_level_appeal_preparation", name="workflowfamily"),
            nullable=False,
        ),
        sa.Column(
            "case_state",
            enum(
                "intake_pending",
                "prior_auth_prep_in_progress",
                "prior_auth_ready_for_review",
                "appeal_prep_in_progress",
                "appeal_ready_for_review",
                name="caseworkflowstate",
            ),
            nullable=False,
        ),
        sa.Column(
            "stop_state",
            enum(
                "terminal_refusal",
                "blocked_non_terminal",
                "escalation_required",
                "reviewer_remediable",
                name="stopstatecategory",
            ),
            nullable=True,
        ),
        sa.Column(
            "review_status",
            enum("not_reviewed", "under_review", "approved", "changes_requested", name="reviewstatus"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint(
            "case_type = 'adult_outpatient_lumbar_spine_mri'",
            name="ck_case_headers_case_type_phase_1",
        ),
        sa.ForeignKeyConstraint(["parent_case_id"], ["case_headers.case_id"]),
        sa.PrimaryKeyConstraint("case_id"),
    )
    op.create_table(
        "artifact_headers",
        sa.Column("artifact_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column(
            "artifact_family",
            enum(
                "extracted_evidence",
                "criterion_mapping",
                "fact_package",
                "readiness_summary",
                "missing_evidence_summary",
                "denial_classification",
                "appeal_draft",
                name="artifactfamily",
            ),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.PrimaryKeyConstraint("artifact_id"),
    )
    op.create_table(
        "artifact_versions",
        sa.Column("artifact_version_id", sa.String(length=64), nullable=False),
        sa.Column("artifact_id", sa.String(length=64), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column(
            "lifecycle_status",
            enum(
                "proposed",
                "schema_valid",
                "provenance_valid",
                "canonical",
                "blocked",
                "superseded",
                name="artifactlifecyclestatus",
            ),
            nullable=False,
        ),
        sa.Column(
            "review_status",
            enum("not_reviewed", "under_review", "approved", "changes_requested", name="reviewstatus_artifact"),
            nullable=False,
        ),
        sa.Column(
            "created_by",
            enum("system", "reviewer", "seed_loader", name="actortype"),
            nullable=False,
        ),
        sa.Column("supersedes_version_id", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint("version_number >= 1", name="ck_artifact_versions_version_number_positive"),
        sa.CheckConstraint(
            "supersedes_version_id IS NULL OR supersedes_version_id != artifact_version_id",
            name="ck_artifact_versions_no_self_supersede",
        ),
        sa.ForeignKeyConstraint(["artifact_id"], ["artifact_headers.artifact_id"]),
        sa.ForeignKeyConstraint(["supersedes_version_id"], ["artifact_versions.artifact_version_id"]),
        sa.PrimaryKeyConstraint("artifact_version_id"),
        sa.UniqueConstraint("artifact_id", "version_number", name="uq_artifact_versions_artifact_version"),
    )
    op.create_table(
        "lumbar_spine_mri_intake_payloads",
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("ordered_study_label", sa.String(length=128), nullable=False),
        sa.Column("indication_summary", sa.String(length=255), nullable=False),
        sa.Column("symptom_duration_summary", sa.String(length=255), nullable=False),
        sa.Column("prior_conservative_therapy_summary", sa.String(length=255), nullable=False),
        sa.Column("neurologic_deficit_present", sa.Boolean(), nullable=False),
        sa.Column("red_flag_indicator_summary", sa.String(length=255), nullable=False),
        sa.Column("ordering_provider_specialty", sa.String(length=128), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.PrimaryKeyConstraint("case_id"),
    )
    op.create_table(
        "audit_events",
        sa.Column("audit_event_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("artifact_id", sa.String(length=64), nullable=True),
        sa.Column("artifact_version_id", sa.String(length=64), nullable=True),
        sa.Column(
            "event_type",
            enum(
                "case_created",
                "case_linked_to_parent",
                "artifact_created",
                "artifact_version_created",
                "review_status_updated",
                name="auditeventtype",
            ),
            nullable=False,
        ),
        sa.Column(
            "actor_type",
            enum("system", "reviewer", "seed_loader", name="actortype_audit"),
            nullable=False,
        ),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["artifact_id"], ["artifact_headers.artifact_id"]),
        sa.ForeignKeyConstraint(["artifact_version_id"], ["artifact_versions.artifact_version_id"]),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.PrimaryKeyConstraint("audit_event_id"),
    )


def downgrade() -> None:
    op.drop_table("audit_events")
    op.drop_table("lumbar_spine_mri_intake_payloads")
    op.drop_table("artifact_versions")
    op.drop_table("artifact_headers")
    op.drop_table("case_headers")
