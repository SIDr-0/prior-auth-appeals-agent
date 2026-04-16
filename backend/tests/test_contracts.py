import pytest
from pydantic import ValidationError

from app.domain.contracts import (
    ArtifactHeader,
    AuditEvent,
    CaseHeader,
    LumbarSpineMriIntakePayload,
)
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


def test_case_header_separates_workflow_stop_and_review_fields() -> None:
    case_header = CaseHeader(
        case_id="case-001",
        parent_case_id=None,
        case_type="adult_outpatient_lumbar_spine_mri",
        workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
        case_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
        stop_state=StopStateCategory.ESCALATION_REQUIRED,
        review_status=ReviewStatus.UNDER_REVIEW,
    )

    assert case_header.workflow_family == WorkflowFamily.PRIOR_AUTH_PREPARATION
    assert case_header.case_state == CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS
    assert case_header.stop_state == StopStateCategory.ESCALATION_REQUIRED
    assert case_header.review_status == ReviewStatus.UNDER_REVIEW
    assert case_header.parent_case_id is None


def test_artifact_header_separates_family_lifecycle_review_and_authorship_fields() -> None:
    artifact_header = ArtifactHeader(
        artifact_id="artifact-001",
        artifact_version_id="artifact-version-001",
        case_id="case-001",
        artifact_family=ArtifactFamily.FACT_PACKAGE,
        lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
        review_status=ReviewStatus.APPROVED,
        created_by=ActorType.REVIEWER,
        version_number=1,
    )

    assert artifact_header.artifact_family == ArtifactFamily.FACT_PACKAGE
    assert artifact_header.lifecycle_status == ArtifactLifecycleStatus.CANONICAL
    assert artifact_header.review_status == ReviewStatus.APPROVED
    assert artifact_header.created_by == ActorType.REVIEWER


def test_case_header_rejects_artifact_lifecycle_field() -> None:
    with pytest.raises(ValidationError):
        CaseHeader(
            case_id="case-001",
            parent_case_id=None,
            case_type="adult_outpatient_lumbar_spine_mri",
            workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
            case_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
            review_status=ReviewStatus.NOT_REVIEWED,
            lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
        )


def test_artifact_header_rejects_case_state_field() -> None:
    with pytest.raises(ValidationError):
        ArtifactHeader(
            artifact_id="artifact-001",
            artifact_version_id="artifact-version-001",
            case_id="case-001",
            artifact_family=ArtifactFamily.READINESS_SUMMARY,
            lifecycle_status=ArtifactLifecycleStatus.PROPOSED,
            review_status=ReviewStatus.NOT_REVIEWED,
            created_by=ActorType.SYSTEM,
            version_number=1,
            case_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
        )


def test_case_type_is_constrained_to_phase_one_scope() -> None:
    with pytest.raises(ValidationError):
        CaseHeader(
            case_id="case-001",
            parent_case_id="case-parent-001",
            case_type="free_form_case_type",
            workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
            case_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
            review_status=ReviewStatus.NOT_REVIEWED,
        )


def test_case_header_supports_optional_parent_case_id() -> None:
    case_header = CaseHeader(
        case_id="case-child-001",
        parent_case_id="case-parent-001",
        case_type="adult_outpatient_lumbar_spine_mri",
        workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
        case_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
        review_status=ReviewStatus.NOT_REVIEWED,
    )

    assert case_header.parent_case_id == "case-parent-001"


def test_audit_event_contract_accepts_payload_and_optional_artifact_version() -> None:
    audit_event = AuditEvent(
        audit_event_id="audit-001",
        case_id="case-001",
        artifact_id="artifact-001",
        artifact_version_id="artifact-version-001",
        event_type=AuditEventType.ARTIFACT_VERSION_CREATED,
        actor_type=ActorType.SYSTEM,
        payload={"summary": "Synthetic artifact version created.", "version_number": 1},
    )

    assert audit_event.artifact_version_id == "artifact-version-001"
    assert audit_event.payload == {
        "summary": "Synthetic artifact version created.",
        "version_number": 1,
    }


def test_lumbar_spine_mri_intake_payload_accepts_structured_synthetic_fields() -> None:
    intake_payload = LumbarSpineMriIntakePayload(
        ordered_study_label="MRI lumbar spine without contrast",
        indication_summary="Persistent low back pain with left leg radicular symptoms.",
        symptom_duration_summary="Symptoms ongoing for 8 weeks despite rest and activity change.",
        prior_conservative_therapy_summary="Completed home exercise program and supervised physical therapy trial.",
        neurologic_deficit_present=False,
        red_flag_indicator_summary="No cauda equina symptoms or constitutional red-flag features reported.",
        ordering_provider_specialty="physical_medicine_and_rehabilitation",
    )

    assert intake_payload.ordered_study_label == "MRI lumbar spine without contrast"
    assert intake_payload.neurologic_deficit_present is False
