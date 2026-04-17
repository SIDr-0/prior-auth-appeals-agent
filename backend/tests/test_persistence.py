from datetime import datetime

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.domain.control_types import (
    ActorType,
    ArtifactFamily,
    ArtifactLifecycleStatus,
    AuditEventType,
    CaseWorkflowState,
    ReviewStatus,
    StopStateCategory,
    WorkflowFamily,
)
from app.persistence.base import Base
from app.persistence.database import create_engine_from_url
from app.persistence.models import (
    PHASE_1_CASE_TYPE,
    ArtifactHeaderRecord,
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseHeaderRecord,
    LumbarSpineMriIntakeRecord,
)
from app.persistence.synthetic_seed import build_synthetic_header_seed


def create_test_session() -> sessionmaker:
    engine = create_engine_from_url("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)


def insert_case(
    session: object,
    *,
    case_id: str,
    parent_case_id: str | None = None,
    workflow_family: WorkflowFamily = WorkflowFamily.PRIOR_AUTH_PREPARATION,
    case_state: CaseWorkflowState = CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
) -> None:
    session.add(
        CaseHeaderRecord(
            case_id=case_id,
            parent_case_id=parent_case_id,
            case_type=PHASE_1_CASE_TYPE,
            workflow_family=workflow_family,
            case_state=case_state,
            stop_state=StopStateCategory.REVIEWER_REMEDIABLE
            if workflow_family == WorkflowFamily.PRIOR_AUTH_PREPARATION
            else None,
            review_status=ReviewStatus.UNDER_REVIEW,
        )
    )
    session.commit()


def test_persistence_schema_supports_explicit_case_and_artifact_controls() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, case_id="case-001")
        session.add(
            ArtifactHeaderRecord(
                artifact_id="artifact-001",
                case_id="case-001",
                artifact_family=ArtifactFamily.FACT_PACKAGE,
            )
        )
        session.commit()
        session.add(
            ArtifactVersionRecord(
                artifact_version_id="artifact-version-001",
                artifact_id="artifact-001",
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.REVIEWER,
                supersedes_version_id=None,
            )
        )
        session.commit()

    with test_session() as session:
        persisted_case = session.scalar(
            select(CaseHeaderRecord).where(CaseHeaderRecord.case_id == "case-001")
        )
        persisted_version = session.scalar(
            select(ArtifactVersionRecord).where(
                ArtifactVersionRecord.artifact_version_id == "artifact-version-001"
            )
        )

        assert persisted_case is not None
        assert persisted_case.case_state == CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS
        assert persisted_case.stop_state == StopStateCategory.REVIEWER_REMEDIABLE
        assert persisted_case.review_status == ReviewStatus.UNDER_REVIEW
        assert persisted_version is not None
        assert persisted_version.created_by == ActorType.REVIEWER


def test_persistence_stores_explicit_enum_values_in_database() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, case_id="case-raw-001")
        session.add(
            ArtifactHeaderRecord(
                artifact_id="artifact-raw-001",
                case_id="case-raw-001",
                artifact_family=ArtifactFamily.READINESS_SUMMARY,
            )
        )
        session.commit()
        session.add(
            ArtifactVersionRecord(
                artifact_version_id="artifact-version-raw-001",
                artifact_id="artifact-raw-001",
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.SCHEMA_VALID,
                review_status=ReviewStatus.UNDER_REVIEW,
                created_by=ActorType.SYSTEM,
                supersedes_version_id=None,
            )
        )
        session.commit()

        case_row = session.execute(
            text(
                "SELECT workflow_family, case_state, stop_state, review_status "
                "FROM case_headers WHERE case_id = :case_id"
            ),
            {"case_id": "case-raw-001"},
        ).one()
        artifact_row = session.execute(
            text(
                "SELECT lifecycle_status, review_status, created_by "
                "FROM artifact_versions WHERE artifact_version_id = :artifact_version_id"
            ),
            {"artifact_version_id": "artifact-version-raw-001"},
        ).one()

    assert case_row == (
        "prior_auth_preparation",
        "prior_auth_prep_in_progress",
        "reviewer_remediable",
        "under_review",
    )
    assert artifact_row == ("schema_valid", "under_review", "system")


def test_persistence_rejects_invalid_case_type_and_invalid_parent_case() -> None:
    test_session = create_test_session()

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-invalid-001",
                parent_case_id="missing-parent-001",
                case_type="invalid_case_type",
                workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
                case_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
                stop_state=None,
                review_status=ReviewStatus.NOT_REVIEWED,
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()


def test_persistence_supports_parent_child_case_lineage() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(
            session,
            case_id="case-parent-001",
            workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
            case_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
        )
        insert_case(
            session,
            case_id="case-child-001",
            parent_case_id="case-parent-001",
            workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
            case_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
        )

    with test_session() as session:
        child_case = session.scalar(
            select(CaseHeaderRecord).where(CaseHeaderRecord.case_id == "case-child-001")
        )

        assert child_case is not None
        assert child_case.parent_case_id == "case-parent-001"
        assert child_case.workflow_family == WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION


def test_artifact_version_linkage_enforces_foreign_keys_and_unique_version_numbers() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, case_id="case-artifact-001")
        session.add(
            ArtifactHeaderRecord(
                artifact_id="artifact-lineage-001",
                case_id="case-artifact-001",
                artifact_family=ArtifactFamily.FACT_PACKAGE,
            )
        )
        session.commit()
        session.add(
            ArtifactVersionRecord(
                artifact_version_id="artifact-version-lineage-001",
                artifact_id="artifact-lineage-001",
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.REVIEWER,
                supersedes_version_id=None,
            )
        )
        session.commit()
        session.add(
            ArtifactVersionRecord(
                artifact_version_id="artifact-version-lineage-002",
                artifact_id="artifact-lineage-001",
                version_number=2,
                lifecycle_status=ArtifactLifecycleStatus.SUPERSEDED,
                review_status=ReviewStatus.CHANGES_REQUESTED,
                created_by=ActorType.REVIEWER,
                supersedes_version_id="artifact-version-lineage-001",
            )
        )
        session.commit()
        session.add(
            ArtifactVersionRecord(
                artifact_version_id="artifact-version-lineage-003",
                artifact_id="artifact-lineage-001",
                version_number=2,
                lifecycle_status=ArtifactLifecycleStatus.PROPOSED,
                review_status=ReviewStatus.NOT_REVIEWED,
                created_by=ActorType.SYSTEM,
                supersedes_version_id=None,
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()


def test_persistence_supports_audit_event_linkage_to_artifact_version() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, case_id="case-audit-001")
        session.add(
            ArtifactHeaderRecord(
                artifact_id="artifact-audit-001",
                case_id="case-audit-001",
                artifact_family=ArtifactFamily.READINESS_SUMMARY,
            )
        )
        session.commit()
        session.add(
            ArtifactVersionRecord(
                artifact_version_id="artifact-version-audit-001",
                artifact_id="artifact-audit-001",
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.SYSTEM,
                supersedes_version_id=None,
            )
        )
        session.commit()
        session.add(
            AuditEventRecord(
                audit_event_id="audit-001",
                case_id="case-audit-001",
                artifact_id="artifact-audit-001",
                artifact_version_id="artifact-version-audit-001",
                event_type=AuditEventType.ARTIFACT_VERSION_CREATED,
                actor_type=ActorType.SYSTEM,
                payload={
                    "summary": "Artifact version attached to audit trail.",
                    "version_number": 1,
                },
                created_at=datetime(2026, 4, 15, 9, 0, 0),
            )
        )
        session.commit()

    with test_session() as session:
        persisted_event = session.scalar(
            select(AuditEventRecord).where(AuditEventRecord.audit_event_id == "audit-001")
        )

        assert persisted_event is not None
        assert persisted_event.artifact_version_id == "artifact-version-audit-001"
        assert persisted_event.event_summary == "Artifact version attached to audit trail."


def test_persistence_rejects_audit_event_with_missing_artifact_version_foreign_key() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, case_id="case-audit-fk-001")
        session.add(
            AuditEventRecord(
                audit_event_id="audit-missing-version-001",
                case_id="case-audit-fk-001",
                artifact_id=None,
                artifact_version_id="missing-artifact-version-001",
                event_type=AuditEventType.ARTIFACT_VERSION_CREATED,
                actor_type=ActorType.SYSTEM,
                payload={"summary": "Attempted audit link to a missing artifact version."},
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()


def test_synthetic_header_seed_inserts_cleanly_into_sqlite_schema() -> None:
    test_session = create_test_session()
    synthetic_seed = build_synthetic_header_seed()

    with test_session() as session:
        session.add_all(synthetic_seed.case_headers)
        session.commit()
        session.add_all(synthetic_seed.artifact_headers)
        session.commit()
        session.add_all(synthetic_seed.artifact_versions)
        session.commit()
        session.add_all(synthetic_seed.intake_payloads)
        session.commit()
        session.add_all(synthetic_seed.audit_events)
        session.commit()

    with test_session() as session:
        assert len(session.scalars(select(CaseHeaderRecord)).all()) == 4
        assert len(session.scalars(select(ArtifactVersionRecord)).all()) == 7
        assert len(session.scalars(select(LumbarSpineMriIntakeRecord)).all()) == 3
        audits = session.scalars(
            select(AuditEventRecord).order_by(AuditEventRecord.created_at.asc())
        ).all()
        assert audits[-1].artifact_version_id == "artifact-version-appeal-draft-001"


def test_persistence_supports_and_constrains_lumbar_spine_mri_intake_payloads() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, case_id="case-intake-001")
        session.add(
            LumbarSpineMriIntakeRecord(
                case_id="case-intake-001",
                ordered_study_label="MRI lumbar spine without contrast",
                indication_summary="Progressive low back pain with unilateral radicular symptoms.",
                symptom_duration_summary="Symptoms present for 6 weeks.",
                prior_conservative_therapy_summary="Trialed NSAID therapy and physical therapy without sufficient improvement.",
                neurologic_deficit_present=True,
                red_flag_indicator_summary="No bowel or bladder dysfunction reported.",
                ordering_provider_specialty="orthopedic_spine",
            )
        )
        session.commit()
        session.add(
            LumbarSpineMriIntakeRecord(
                case_id="case-intake-001",
                ordered_study_label="MRI lumbar spine with and without contrast",
                indication_summary="Duplicate intake payload.",
                symptom_duration_summary="Symptoms present for 10 weeks.",
                prior_conservative_therapy_summary="Completed physical therapy and medication trial.",
                neurologic_deficit_present=False,
                red_flag_indicator_summary="No red-flag symptoms documented.",
                ordering_provider_specialty="pain_medicine",
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()
