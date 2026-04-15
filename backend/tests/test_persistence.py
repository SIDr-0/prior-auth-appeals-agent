import pytest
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
from app.persistence.models import PHASE_1_CASE_TYPE, ArtifactHeaderRecord, CaseHeaderRecord


def test_persistence_schema_supports_case_and_artifact_headers() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        case_record = CaseHeaderRecord(
            case_id="case-001",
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
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
                stop_state_category=StopStateCategory.ESCALATION_REQUIRED,
            )
        )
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
                case_type="invalid_case_type",
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state_category=None,
            )
        )

        with pytest.raises(IntegrityError):
            session.commit()
