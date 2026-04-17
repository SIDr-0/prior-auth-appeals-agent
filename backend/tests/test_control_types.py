from app.domain.control_types import (
    ActorType,
    ArtifactFamily,
    ArtifactLifecycleStatus,
    AuditEventType,
    CaseWorkflowState,
    CriterionStatus,
    EvidenceType,
    PriorAuthEvaluationOutcome,
    ReviewStatus,
    SourceDocumentType,
    StopStateCategory,
    WorkflowFamily,
)


def test_control_type_definitions_include_locked_values() -> None:
    assert WorkflowFamily.PRIOR_AUTH_PREPARATION == "prior_auth_preparation"
    assert WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION == "first_level_appeal_preparation"

    assert CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS == "prior_auth_prep_in_progress"
    assert CaseWorkflowState.APPEAL_PREP_IN_PROGRESS == "appeal_prep_in_progress"

    assert ArtifactFamily.EXTRACTED_EVIDENCE == "extracted_evidence"
    assert ArtifactFamily.CRITERION_MAPPING == "criterion_mapping"
    assert ArtifactFamily.FACT_PACKAGE == "fact_package"
    assert ArtifactFamily.READINESS_SUMMARY == "readiness_summary"
    assert ArtifactFamily.MISSING_EVIDENCE_SUMMARY == "missing_evidence_summary"
    assert ArtifactFamily.DENIAL_CLASSIFICATION == "denial_classification"
    assert ArtifactFamily.APPEAL_DRAFT == "appeal_draft"

    assert ArtifactLifecycleStatus.PROPOSED == "proposed"
    assert ArtifactLifecycleStatus.SCHEMA_VALID == "schema_valid"
    assert ArtifactLifecycleStatus.PROVENANCE_VALID == "provenance_valid"
    assert ArtifactLifecycleStatus.CANONICAL == "canonical"
    assert ArtifactLifecycleStatus.BLOCKED == "blocked"
    assert ArtifactLifecycleStatus.SUPERSEDED == "superseded"

    assert ReviewStatus.APPROVED == "approved"
    assert ReviewStatus.CHANGES_REQUESTED == "changes_requested"

    assert ActorType.SYSTEM == "system"
    assert ActorType.REVIEWER == "reviewer"
    assert ActorType.SEED_LOADER == "seed_loader"

    assert AuditEventType.CASE_CREATED == "case_created"
    assert AuditEventType.CASE_LINKED_TO_PARENT == "case_linked_to_parent"
    assert AuditEventType.ARTIFACT_VERSION_CREATED == "artifact_version_created"
    assert AuditEventType.ARTIFACT_VERSION_SUPERSEDED == "artifact_version_superseded"
    assert AuditEventType.PRIOR_AUTH_EVALUATION_REQUESTED == "prior_auth_evaluation_requested"
    assert AuditEventType.PRIOR_AUTH_EVALUATION_READY == "prior_auth_evaluation_ready"
    assert (
        AuditEventType.PRIOR_AUTH_EVALUATION_BLOCKED_MISSING_EVIDENCE
        == "prior_auth_evaluation_blocked_missing_evidence"
    )
    assert AuditEventType.PRIOR_AUTH_EVALUATION_ESCALATED == "prior_auth_evaluation_escalated"

    assert SourceDocumentType.ORDER_NOTE == "order_note"
    assert SourceDocumentType.DENIAL_NOTICE == "denial_notice"

    assert EvidenceType.SYMPTOM_DURATION == "symptom_duration"
    assert EvidenceType.DENIAL_RATIONALE == "denial_rationale"

    assert StopStateCategory.TERMINAL_REFUSAL == "terminal_refusal"
    assert StopStateCategory.BLOCKED_NON_TERMINAL == "blocked_non_terminal"
    assert StopStateCategory.ESCALATION_REQUIRED == "escalation_required"
    assert StopStateCategory.REVIEWER_REMEDIABLE == "reviewer_remediable"

    assert CriterionStatus.SATISFIED == "satisfied"
    assert CriterionStatus.MISSING_EVIDENCE == "missing_evidence"
    assert CriterionStatus.CONFLICTING_EVIDENCE == "conflicting_evidence"
    assert CriterionStatus.NOT_APPLICABLE == "not_applicable"
    assert CriterionStatus.UNRESOLVED == "unresolved"

    assert PriorAuthEvaluationOutcome.READY == "ready"
    assert PriorAuthEvaluationOutcome.BLOCKED_MISSING_EVIDENCE == "blocked_missing_evidence"
    assert PriorAuthEvaluationOutcome.ESCALATED == "escalated"


def test_control_type_concepts_remain_separate() -> None:
    assert WorkflowFamily is not CaseWorkflowState
    assert ArtifactFamily is not ArtifactLifecycleStatus
    assert ReviewStatus is not StopStateCategory
    assert ActorType is not AuditEventType
    assert SourceDocumentType is not EvidenceType
    assert CriterionStatus is not ArtifactLifecycleStatus


def test_case_workflow_state_excludes_stop_style_values() -> None:
    values = {state.value for state in CaseWorkflowState}

    assert "stopped" not in values


def test_audit_event_types_do_not_overlap_case_states() -> None:
    assert {state.value for state in CaseWorkflowState}.isdisjoint(
        {event_type.value for event_type in AuditEventType}
    )
