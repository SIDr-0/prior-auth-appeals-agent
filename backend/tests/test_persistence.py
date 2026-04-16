import pytest
from datetime import datetime
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.domain.control_types import (
    ArtifactFamily,
    ArtifactLifecycleStatus,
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
    AuditEventRecord,
    CaseHeaderRecord,
    LumbarSpineMriIntakeRecord,
)
from app.persistence.synthetic_seed import build_synthetic_header_seed


def test_persistence_schema_supports_case_and_artifact_headers() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        case_record = CaseHeaderRecord(
            case_id="case-001",
            parent_case_id=None,
            case_type="adult_outpatient_lumbar_spine_mri",
            workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
            case_workflow_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
            stop_state_category=StopStateCategory.REVIEWER_REMEDIABLE,
        )
        artifact_record = ArtifactHeaderRecord(
            artifact_id="artifact-001",
            case_id="case-001",
            artifact_family=ArtifactFamily.FACT_PACKAGE,
            lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
            review_status=ReviewStatus.APPROVED,
            version_number=1,
        )

        session.add(case_record)
        session.commit()

        session.add(artifact_record)
        session.commit()

    with test_session() as session:
        persisted_case = session.scalar(
            select(CaseHeaderRecord).where(CaseHeaderRecord.case_id == "case-001")
        )
        persisted_artifact = session.scalar(
            select(ArtifactHeaderRecord).where(ArtifactHeaderRecord.artifact_id == "artifact-001")
        )

        assert persisted_case is not None
        assert persisted_case.workflow_family == WorkflowFamily.PRIOR_AUTH_PREPARATION
        assert persisted_case.stop_state_category == StopStateCategory.REVIEWER_REMEDIABLE

        assert persisted_artifact is not None
        assert persisted_artifact.case_id == "case-001"
        assert persisted_artifact.artifact_family == ArtifactFamily.FACT_PACKAGE
        assert persisted_artifact.lifecycle_status == ArtifactLifecycleStatus.CANONICAL
        assert persisted_artifact.review_status == ReviewStatus.APPROVED


def test_persistence_stores_explicit_enum_values_in_database() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-raw-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
                stop_state_category=StopStateCategory.ESCALATION_REQUIRED,
            )
        )
        session.commit()

        session.add(
            ArtifactHeaderRecord(
                artifact_id="artifact-raw-001",
                case_id="case-raw-001",
                artifact_family=ArtifactFamily.READINESS_SUMMARY,
                lifecycle_status=ArtifactLifecycleStatus.SCHEMA_VALID,
                review_status=ReviewStatus.UNDER_REVIEW,
                version_number=1,
            )
        )
        session.commit()

        case_row = session.execute(
            text(
                """
                SELECT workflow_family, case_workflow_state, stop_state_category
                FROM case_headers
                WHERE case_id = :case_id
                """
            ),
            {"case_id": "case-raw-001"},
        ).one()
        artifact_row = session.execute(
            text(
                """
                SELECT artifact_family, lifecycle_status, review_status
                FROM artifact_headers
                WHERE artifact_id = :artifact_id
                """
            ),
            {"artifact_id": "artifact-raw-001"},
        ).one()

    assert case_row == (
        "prior_auth_preparation",
        "prior_auth_ready_for_review",
        "escalation_required",
    )
    assert artifact_row == (
        "readiness_summary",
        "schema_valid",
        "under_review",
    )


def test_persistence_rejects_invalid_case_type_at_database_level() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-invalid-001",
                parent_case_id=None,
                case_type="invalid_case_type",
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )

        with pytest.raises(IntegrityError):
            session.commit()


def test_persistence_supports_case_audit_events_with_created_at() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-audit-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )
        session.commit()

        session.add(
            AuditEventRecord(
                audit_event_id="audit-001",
                case_id="case-audit-001",
                artifact_id=None,
                event_type="case_created",
                actor_type="system",
                event_summary="Case header persisted for intake preparation.",
            )
        )
        session.commit()

    with test_session() as session:
        persisted_event = session.scalar(
            select(AuditEventRecord).where(AuditEventRecord.audit_event_id == "audit-001")
        )

        assert persisted_event is not None
        assert persisted_event.case_id == "case-audit-001"
        assert persisted_event.artifact_id is None
        assert persisted_event.created_at is not None


def test_persistence_supports_artifact_linked_audit_events_in_creation_order() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-audit-ordered-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
                stop_state_category=None,
            )
        )
        session.commit()

        session.add(
            ArtifactHeaderRecord(
                artifact_id="artifact-audit-001",
                case_id="case-audit-ordered-001",
                artifact_family=ArtifactFamily.READINESS_SUMMARY,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                version_number=1,
            )
        )
        session.commit()

        session.add_all(
            [
                AuditEventRecord(
                    audit_event_id="audit-ordered-001",
                    case_id="case-audit-ordered-001",
                    artifact_id=None,
                    event_type="review_requested",
                    actor_type="system",
                    event_summary="Case advanced for reviewer attention.",
                    created_at=datetime(2026, 4, 15, 9, 0, 0),
                ),
                AuditEventRecord(
                    audit_event_id="audit-ordered-002",
                    case_id="case-audit-ordered-001",
                    artifact_id="artifact-audit-001",
                    event_type="artifact_attached",
                    actor_type="reviewer",
                    event_summary="Readiness summary linked to the case audit trail.",
                    created_at=datetime(2026, 4, 15, 9, 5, 0),
                ),
            ]
        )
        session.commit()

    with test_session() as session:
        ordered_events = session.scalars(
            select(AuditEventRecord)
            .where(AuditEventRecord.case_id == "case-audit-ordered-001")
            .order_by(AuditEventRecord.created_at.asc(), AuditEventRecord.audit_event_id.asc())
        ).all()

        assert [event.audit_event_id for event in ordered_events] == [
            "audit-ordered-001",
            "audit-ordered-002",
        ]
        assert ordered_events[1].artifact_id == "artifact-audit-001"


def test_persistence_rejects_artifact_with_missing_case_foreign_key() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            ArtifactHeaderRecord(
                artifact_id="artifact-orphan-001",
                case_id="missing-case-001",
                artifact_family=ArtifactFamily.FACT_PACKAGE,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                version_number=1,
            )
        )

        with pytest.raises(IntegrityError):
            session.commit()


def test_persistence_rejects_audit_event_with_missing_case_foreign_key() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            AuditEventRecord(
                audit_event_id="audit-orphan-case-001",
                case_id="missing-case-001",
                artifact_id=None,
                event_type="case_review_requested",
                actor_type="system",
                event_summary="Attempted audit event without a persisted case.",
            )
        )

        with pytest.raises(IntegrityError):
            session.commit()


def test_persistence_rejects_audit_event_with_missing_artifact_foreign_key() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-audit-fk-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )
        session.add(
            AuditEventRecord(
                audit_event_id="audit-orphan-artifact-001",
                case_id="case-audit-fk-001",
                artifact_id="missing-artifact-001",
                event_type="artifact_link_attempted",
                actor_type="system",
                event_summary="Attempted audit event without a persisted artifact.",
            )
        )

        with pytest.raises(IntegrityError):
            session.commit()


def test_persistence_supports_standalone_case_without_parent_case_id() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-standalone-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
                stop_state_category=None,
            )
        )
        session.commit()

    with test_session() as session:
        standalone_case = session.scalar(
            select(CaseHeaderRecord).where(CaseHeaderRecord.case_id == "case-standalone-001")
        )

        assert standalone_case is not None
        assert standalone_case.parent_case_id is None


def test_persistence_supports_child_case_with_existing_parent_case_id() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-parent-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
                stop_state_category=None,
            )
        )
        session.commit()

        session.add(
            CaseHeaderRecord(
                case_id="case-child-001",
                parent_case_id="case-parent-001",
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
                case_workflow_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )
        session.commit()

    with test_session() as session:
        child_case = session.scalar(
            select(CaseHeaderRecord).where(CaseHeaderRecord.case_id == "case-child-001")
        )

        assert child_case is not None
        assert child_case.parent_case_id == "case-parent-001"


def test_persistence_rejects_invalid_parent_case_id_at_database_level() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-child-invalid-parent-001",
                parent_case_id="missing-parent-001",
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
                case_workflow_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )

        with pytest.raises(IntegrityError):
            session.commit()


def test_synthetic_header_seed_inserts_cleanly_into_sqlite_schema() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    synthetic_seed = build_synthetic_header_seed()

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add_all(synthetic_seed.case_headers)
        session.commit()

        session.add_all(synthetic_seed.artifact_headers)
        session.commit()

        session.add_all(synthetic_seed.audit_events)
        session.commit()

    with test_session() as session:
        seeded_cases = session.scalars(
            select(CaseHeaderRecord).order_by(CaseHeaderRecord.case_id.asc())
        ).all()
        seeded_artifacts = session.scalars(
            select(ArtifactHeaderRecord).order_by(ArtifactHeaderRecord.artifact_id.asc())
        ).all()
        seeded_audits = session.scalars(
            select(AuditEventRecord).order_by(AuditEventRecord.created_at.asc())
        ).all()

        assert len(seeded_cases) == 2
        assert len(seeded_artifacts) == 4
        assert len(seeded_audits) == 4
        seeded_cases_by_id = {case.case_id: case for case in seeded_cases}
        assert seeded_cases_by_id["case-prior-auth-001"].parent_case_id is None
        assert seeded_cases_by_id["case-appeal-001"].parent_case_id == "case-prior-auth-001"
        assert {artifact.case_id for artifact in seeded_artifacts} == {
            "case-prior-auth-001",
            "case-appeal-001",
        }
        assert {event.case_id for event in seeded_audits} == {
            "case-prior-auth-001",
            "case-appeal-001",
        }
        assert {event.artifact_id for event in seeded_audits if event.artifact_id is not None} == {
            "artifact-fact-package-001",
            "artifact-appeal-draft-001",
        }


def test_persistence_supports_lumbar_spine_mri_intake_payload_linked_to_case() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-intake-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )
        session.commit()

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

    with test_session() as session:
        intake_payload = session.scalar(
            select(LumbarSpineMriIntakeRecord).where(
                LumbarSpineMriIntakeRecord.case_id == "case-intake-001"
            )
        )

        assert intake_payload is not None
        assert intake_payload.case_id == "case-intake-001"
        assert intake_payload.neurologic_deficit_present is True
        assert intake_payload.ordering_provider_specialty == "orthopedic_spine"


def test_persistence_rejects_multiple_lumbar_spine_mri_intake_payloads_for_one_case() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add(
            CaseHeaderRecord(
                case_id="case-intake-unique-001",
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )
        session.commit()

        session.add(
            LumbarSpineMriIntakeRecord(
                case_id="case-intake-unique-001",
                ordered_study_label="MRI lumbar spine without contrast",
                indication_summary="Low back pain with radicular symptoms.",
                symptom_duration_summary="Symptoms present for 4 weeks.",
                prior_conservative_therapy_summary="Completed analgesic and stretching trial.",
                neurologic_deficit_present=False,
                red_flag_indicator_summary="No high-risk red-flag symptoms identified.",
                ordering_provider_specialty="family_medicine",
            )
        )
        session.commit()

        session.add(
            LumbarSpineMriIntakeRecord(
                case_id="case-intake-unique-001",
                ordered_study_label="MRI lumbar spine with and without contrast",
                indication_summary="Worsening pain after conservative therapy failure.",
                symptom_duration_summary="Symptoms present for 10 weeks.",
                prior_conservative_therapy_summary="Completed physical therapy and medication trial.",
                neurologic_deficit_present=False,
                red_flag_indicator_summary="No red-flag symptoms documented.",
                ordering_provider_specialty="pain_medicine",
            )
        )

        with pytest.raises(IntegrityError):
            session.commit()
