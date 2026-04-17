"""truth layer schema

Revision ID: 0002_truth_layer_schema
Revises: 0001_control_backbone_initial
Create Date: 2026-04-16 00:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0002_truth_layer_schema"
down_revision = "0001_control_backbone_initial"
branch_labels = None
depends_on = None


def enum(*values: str, name: str) -> sa.Enum:
    return sa.Enum(*values, name=name, native_enum=False, create_constraint=True)


def upgrade() -> None:
    op.create_table(
        "source_documents",
        sa.Column("source_document_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column(
            "document_type",
            enum(
                "order_note",
                "clinic_note",
                "therapy_note",
                "denial_notice",
                "internal_policy_reference",
                name="sourcedocumenttype",
            ),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("synthetic_identifier", sa.String(length=128), nullable=False),
        sa.Column("document_date", sa.Date(), nullable=True),
        sa.Column("body_text", sa.String(length=4000), nullable=True),
        sa.Column("content_payload", sa.JSON(), nullable=True),
        sa.Column("provenance_metadata", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.PrimaryKeyConstraint("source_document_id"),
    )
    op.create_table(
        "policy_snapshots",
        sa.Column("policy_snapshot_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("case_type", sa.String(length=64), nullable=False),
        sa.Column("policy_identifier", sa.String(length=128), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("policy_version", sa.String(length=64), nullable=True),
        sa.Column("effective_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint(
            "case_type = 'adult_outpatient_lumbar_spine_mri'",
            name="ck_policy_snapshots_case_type_phase_1",
        ),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.PrimaryKeyConstraint("policy_snapshot_id"),
        sa.UniqueConstraint("case_id"),
    )
    op.create_table(
        "policy_criteria",
        sa.Column("policy_criterion_id", sa.String(length=64), nullable=False),
        sa.Column("policy_snapshot_id", sa.String(length=64), nullable=False),
        sa.Column("criterion_order", sa.Integer(), nullable=False),
        sa.Column("criterion_key", sa.String(length=64), nullable=False),
        sa.Column("description", sa.String(length=512), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint("criterion_order >= 1", name="ck_policy_criteria_order_positive"),
        sa.ForeignKeyConstraint(["policy_snapshot_id"], ["policy_snapshots.policy_snapshot_id"]),
        sa.PrimaryKeyConstraint("policy_criterion_id"),
        sa.UniqueConstraint("policy_snapshot_id", "criterion_key", name="uq_policy_criteria_snapshot_key"),
        sa.UniqueConstraint("policy_snapshot_id", "criterion_order", name="uq_policy_criteria_snapshot_order"),
    )
    op.create_table(
        "evidence_ledger_entries",
        sa.Column("evidence_ledger_entry_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("source_document_id", sa.String(length=64), nullable=False),
        sa.Column(
            "evidence_type",
            enum(
                "symptom_duration",
                "conservative_therapy",
                "radicular_symptoms",
                "neurologic_deficit",
                "denial_rationale",
                "medical_necessity",
                name="evidencetype",
            ),
            nullable=False,
        ),
        sa.Column("fact_text", sa.String(length=512), nullable=False),
        sa.Column("normalized_value", sa.JSON(), nullable=True),
        sa.Column("provenance_locator", sa.String(length=255), nullable=False),
        sa.Column("is_verified", sa.Boolean(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.ForeignKeyConstraint(["source_document_id"], ["source_documents.source_document_id"]),
        sa.PrimaryKeyConstraint("evidence_ledger_entry_id"),
    )
    op.create_table(
        "case_criterion_assessments",
        sa.Column("case_criterion_assessment_id", sa.String(length=64), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("policy_criterion_id", sa.String(length=64), nullable=False),
        sa.Column(
            "criterion_status",
            enum(
                "satisfied",
                "missing_evidence",
                "conflicting_evidence",
                "not_applicable",
                "unresolved",
                name="criterionstatus",
            ),
            nullable=False,
        ),
        sa.Column("rationale_summary", sa.String(length=512), nullable=False),
        sa.Column("requires_escalation", sa.Boolean(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["case_headers.case_id"]),
        sa.ForeignKeyConstraint(["policy_criterion_id"], ["policy_criteria.policy_criterion_id"]),
        sa.PrimaryKeyConstraint("case_criterion_assessment_id"),
        sa.UniqueConstraint("case_id", "policy_criterion_id", name="uq_case_criterion_assessments_case_criterion"),
    )
    op.create_table(
        "criterion_assessment_evidence_links",
        sa.Column("criterion_assessment_evidence_link_id", sa.String(length=64), nullable=False),
        sa.Column("case_criterion_assessment_id", sa.String(length=64), nullable=False),
        sa.Column("evidence_ledger_entry_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(
            ["case_criterion_assessment_id"],
            ["case_criterion_assessments.case_criterion_assessment_id"],
        ),
        sa.ForeignKeyConstraint(
            ["evidence_ledger_entry_id"],
            ["evidence_ledger_entries.evidence_ledger_entry_id"],
        ),
        sa.PrimaryKeyConstraint("criterion_assessment_evidence_link_id"),
        sa.UniqueConstraint(
            "case_criterion_assessment_id",
            "evidence_ledger_entry_id",
            name="uq_criterion_assessment_evidence_links",
        ),
    )


def downgrade() -> None:
    op.drop_table("criterion_assessment_evidence_links")
    op.drop_table("case_criterion_assessments")
    op.drop_table("evidence_ledger_entries")
    op.drop_table("policy_criteria")
    op.drop_table("policy_snapshots")
    op.drop_table("source_documents")
