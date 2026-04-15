from app.domain.control_types import (
    ArtifactFamily,
    ArtifactLifecycleStatus,
    CaseWorkflowState,
    CriterionStatus,
    ReviewStatus,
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

    assert StopStateCategory.TERMINAL_REFUSAL == "terminal_refusal"
    assert StopStateCategory.BLOCKED_NON_TERMINAL == "blocked_non_terminal"
    assert StopStateCategory.ESCALATION_REQUIRED == "escalation_required"
    assert StopStateCategory.REVIEWER_REMEDIABLE == "reviewer_remediable"

    assert CriterionStatus.SATISFIED == "satisfied"
    assert CriterionStatus.MISSING_EVIDENCE == "missing_evidence"
    assert CriterionStatus.CONFLICTING_EVIDENCE == "conflicting_evidence"
    assert CriterionStatus.NOT_APPLICABLE == "not_applicable"
    assert CriterionStatus.UNRESOLVED == "unresolved"


def test_control_type_concepts_remain_separate() -> None:
    assert WorkflowFamily is not CaseWorkflowState
    assert ArtifactFamily is not ArtifactLifecycleStatus
    assert ReviewStatus is not StopStateCategory
    assert CriterionStatus is not ArtifactLifecycleStatus


def test_case_workflow_state_excludes_stop_style_values() -> None:
    values = {state.value for state in CaseWorkflowState}

    assert "stopped" not in values
