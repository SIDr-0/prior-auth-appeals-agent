from enum import StrEnum


class WorkflowFamily(StrEnum):
    """Top-level workflow family, distinct from case state and stop semantics."""

    PRIOR_AUTH_PREPARATION = "prior_auth_preparation"
    FIRST_LEVEL_APPEAL_PREPARATION = "first_level_appeal_preparation"


class CaseWorkflowState(StrEnum):
    """Operational case progress only, without stop or escalation semantics."""

    INTAKE_PENDING = "intake_pending"
    PRIOR_AUTH_PREP_IN_PROGRESS = "prior_auth_prep_in_progress"
    PRIOR_AUTH_READY_FOR_REVIEW = "prior_auth_ready_for_review"
    APPEAL_PREP_IN_PROGRESS = "appeal_prep_in_progress"
    APPEAL_READY_FOR_REVIEW = "appeal_ready_for_review"


class ArtifactFamily(StrEnum):
    """Artifact kind for traceable reasoning outputs, not artifact maturity."""

    EXTRACTED_EVIDENCE = "extracted_evidence"
    CRITERION_MAPPING = "criterion_mapping"
    FACT_PACKAGE = "fact_package"
    READINESS_SUMMARY = "readiness_summary"
    MISSING_EVIDENCE_SUMMARY = "missing_evidence_summary"
    DENIAL_CLASSIFICATION = "denial_classification"
    APPEAL_DRAFT = "appeal_draft"


class ArtifactLifecycleStatus(StrEnum):
    """Artifact maturity and control status, distinct from case workflow state."""

    PROPOSED = "proposed"
    SCHEMA_VALID = "schema_valid"
    PROVENANCE_VALID = "provenance_valid"
    CANONICAL = "canonical"
    BLOCKED = "blocked"
    SUPERSEDED = "superseded"


class ReviewStatus(StrEnum):
    """Human review posture, kept separate from stop-state categories."""

    NOT_REVIEWED = "not_reviewed"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    CHANGES_REQUESTED = "changes_requested"


class ActorType(StrEnum):
    """Actor source for internal traceability and authored artifacts."""

    SYSTEM = "system"
    REVIEWER = "reviewer"
    SEED_LOADER = "seed_loader"


class AuditEventType(StrEnum):
    """Explicit internal audit events, distinct from workflow state or review status."""

    CASE_CREATED = "case_created"
    CASE_LINKED_TO_PARENT = "case_linked_to_parent"
    ARTIFACT_CREATED = "artifact_created"
    ARTIFACT_VERSION_CREATED = "artifact_version_created"
    ARTIFACT_VERSION_SUPERSEDED = "artifact_version_superseded"
    PRIOR_AUTH_EVALUATION_REQUESTED = "prior_auth_evaluation_requested"
    PRIOR_AUTH_EVALUATION_READY = "prior_auth_evaluation_ready"
    PRIOR_AUTH_EVALUATION_BLOCKED_MISSING_EVIDENCE = "prior_auth_evaluation_blocked_missing_evidence"
    PRIOR_AUTH_EVALUATION_ESCALATED = "prior_auth_evaluation_escalated"
    REVIEW_STATUS_UPDATED = "review_status_updated"


class SourceDocumentType(StrEnum):
    """Passive inbound or internal reference document classes for synthetic case truth."""

    ORDER_NOTE = "order_note"
    CLINIC_NOTE = "clinic_note"
    THERAPY_NOTE = "therapy_note"
    DENIAL_NOTICE = "denial_notice"
    INTERNAL_POLICY_REFERENCE = "internal_policy_reference"


class EvidenceType(StrEnum):
    """Bounded evidence ledger categories for policy criterion support."""

    SYMPTOM_DURATION = "symptom_duration"
    CONSERVATIVE_THERAPY = "conservative_therapy"
    RADICULAR_SYMPTOMS = "radicular_symptoms"
    NEUROLOGIC_DEFICIT = "neurologic_deficit"
    DENIAL_RATIONALE = "denial_rationale"
    MEDICAL_NECESSITY = "medical_necessity"


class StopStateCategory(StrEnum):
    """High-level stop semantics, not case progress or artifact lifecycle."""

    TERMINAL_REFUSAL = "terminal_refusal"
    BLOCKED_NON_TERMINAL = "blocked_non_terminal"
    ESCALATION_REQUIRED = "escalation_required"
    REVIEWER_REMEDIABLE = "reviewer_remediable"


class CriterionStatus(StrEnum):
    """Evidence posture for one criterion, not case progress or artifact maturity."""

    SATISFIED = "satisfied"
    MISSING_EVIDENCE = "missing_evidence"
    CONFLICTING_EVIDENCE = "conflicting_evidence"
    NOT_APPLICABLE = "not_applicable"
    UNRESOLVED = "unresolved"


class PriorAuthEvaluationOutcome(StrEnum):
    """Deterministic prior-auth branch outcome for one evaluation run."""

    READY = "ready"
    BLOCKED_MISSING_EVIDENCE = "blocked_missing_evidence"
    ESCALATED = "escalated"
