from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.control_types import (
    ActorType,
    ArtifactFamily,
    ArtifactLifecycleStatus,
    AuditEventType,
    CaseWorkflowState,
    CriterionStatus,
    PriorAuthEvaluationOutcome,
    ReviewStatus,
    StopStateCategory,
    WorkflowFamily,
)
from app.persistence.models import (
    PHASE_1_CASE_TYPE,
    ArtifactHeaderRecord,
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseHeaderRecord,
    PolicyCriterionRecord,
    PolicySnapshotRecord,
    PriorAuthMissingEvidenceSummaryItemRecord,
    PriorAuthMissingEvidenceSummaryRecord,
    PriorAuthReadinessSummaryItemRecord,
    PriorAuthReadinessSummaryRecord,
)
from app.persistence.queries import (
    CaseCriterionAssessmentListItem,
    PriorAuthMissingEvidenceSummaryItemView,
    PriorAuthReadinessSummaryItemView,
    get_case_header_by_id,
    get_current_canonical_prior_auth_missing_evidence_summary,
    get_current_canonical_prior_auth_readiness_summary,
    list_case_criterion_assessments_for_case,
    list_evidence_ledger_entries_for_case,
)


class PriorAuthEvaluationError(Exception):
    """Base prior-auth evaluation failure with an explicit HTTP-compatible status."""

    def __init__(self, *, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


@dataclass(frozen=True)
class PriorAuthEvaluationResult:
    """Deterministic result surface for one prior-auth evaluation run."""

    case_id: str
    outcome: PriorAuthEvaluationOutcome
    case_state: CaseWorkflowState
    stop_state: StopStateCategory | None
    readiness_summary: PriorAuthReadinessSummaryItemView | None
    missing_evidence_summary: PriorAuthMissingEvidenceSummaryItemView | None


@dataclass(frozen=True)
class _EvaluationAssessment:
    policy_criterion_id: str
    criterion_key: str
    criterion_order: int
    criterion_status: CriterionStatus
    rationale_summary: str
    requires_escalation: bool
    evidence_ledger_entry_ids: list[str]


def _new_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


def _utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _add_audit_event(
    session: Session,
    *,
    case_id: str,
    event_type: AuditEventType,
    artifact_id: str | None = None,
    artifact_version_id: str | None = None,
    payload: dict[str, object] | None = None,
) -> None:
    session.add(
        AuditEventRecord(
            audit_event_id=_new_id("audit"),
            case_id=case_id,
            artifact_id=artifact_id,
            artifact_version_id=artifact_version_id,
            event_type=event_type,
            actor_type=ActorType.SYSTEM,
            payload=payload,
            created_at=_utcnow(),
        )
    )


def _resolve_case_or_raise(session: Session, case_id: str) -> CaseHeaderRecord:
    case_header = get_case_header_by_id(session, case_id)
    if case_header is None:
        raise PriorAuthEvaluationError(status_code=404, detail="Case not found")
    if case_header.workflow_family != WorkflowFamily.PRIOR_AUTH_PREPARATION:
        raise PriorAuthEvaluationError(
            status_code=409,
            detail="Prior-auth evaluation endpoint only supports prior-auth workflow-family cases",
        )
    if case_header.case_type != PHASE_1_CASE_TYPE:
        raise PriorAuthEvaluationError(
            status_code=409,
            detail="Prior-auth evaluation endpoint only supports the Phase 1 lumbar MRI case type",
        )
    return case_header


def _build_evaluation_assessments(
    session: Session,
    *,
    case_id: str,
) -> tuple[PolicySnapshotRecord, list[_EvaluationAssessment]]:
    policy_snapshot = session.scalar(
        select(PolicySnapshotRecord).where(PolicySnapshotRecord.case_id == case_id)
    )
    if policy_snapshot is None:
        raise PriorAuthEvaluationError(
            status_code=409,
            detail="Prior-auth evaluation refused because the case is missing a policy snapshot",
        )

    policy_criteria = session.scalars(
        select(PolicyCriterionRecord)
        .where(PolicyCriterionRecord.policy_snapshot_id == policy_snapshot.policy_snapshot_id)
        .order_by(PolicyCriterionRecord.criterion_order.asc(), PolicyCriterionRecord.policy_criterion_id.asc())
    ).all()
    if not policy_criteria:
        raise PriorAuthEvaluationError(
            status_code=409,
            detail="Prior-auth evaluation refused because the policy snapshot has no criteria",
        )

    assessments = list_case_criterion_assessments_for_case(session, case_id)
    assessments_by_criterion = {
        assessment.policy_criterion_id: assessment for assessment in assessments
    }
    evidence_entries = {
        entry.evidence_ledger_entry_id: entry
        for entry in list_evidence_ledger_entries_for_case(session, case_id)
    }

    evaluation_assessments: list[_EvaluationAssessment] = []
    for criterion in policy_criteria:
        assessment = assessments_by_criterion.get(criterion.policy_criterion_id)
        if assessment is None:
            raise PriorAuthEvaluationError(
                status_code=409,
                detail=(
                    "Prior-auth evaluation refused because one or more policy criteria "
                    "are missing case criterion assessments"
                ),
            )
        _validate_assessment_inputs(assessment, evidence_entries)
        evaluation_assessments.append(
            _EvaluationAssessment(
                policy_criterion_id=criterion.policy_criterion_id,
                criterion_key=criterion.criterion_key,
                criterion_order=criterion.criterion_order,
                criterion_status=CriterionStatus(assessment.criterion_status),
                rationale_summary=assessment.rationale_summary,
                requires_escalation=assessment.requires_escalation,
                evidence_ledger_entry_ids=assessment.evidence_ledger_entry_ids,
            )
        )

    return policy_snapshot, evaluation_assessments


def _validate_assessment_inputs(
    assessment: CaseCriterionAssessmentListItem,
    evidence_entries: dict[str, object],
) -> None:
    criterion_status = CriterionStatus(assessment.criterion_status)
    if criterion_status in {
        CriterionStatus.SATISFIED,
        CriterionStatus.CONFLICTING_EVIDENCE,
        CriterionStatus.UNRESOLVED,
    } and not assessment.evidence_ledger_entry_ids:
        raise PriorAuthEvaluationError(
            status_code=409,
            detail=(
                "Prior-auth evaluation refused because one or more criterion assessments "
                "are missing linked evidence provenance"
            ),
        )

    for evidence_ledger_entry_id in assessment.evidence_ledger_entry_ids:
        evidence_entry = evidence_entries.get(evidence_ledger_entry_id)
        if evidence_entry is None:
            raise PriorAuthEvaluationError(
                status_code=409,
                detail=(
                    "Prior-auth evaluation refused because one or more linked evidence "
                    "entries are missing from the evidence ledger"
                ),
            )
        if not evidence_entry.source_document_id or not evidence_entry.provenance_locator:
            raise PriorAuthEvaluationError(
                status_code=409,
                detail=(
                    "Prior-auth evaluation refused because one or more evidence entries "
                    "are missing source provenance"
                ),
            )


def _determine_outcome(
    assessments: list[_EvaluationAssessment],
) -> PriorAuthEvaluationOutcome:
    applicable_assessments = [
        assessment
        for assessment in assessments
        if assessment.criterion_status != CriterionStatus.NOT_APPLICABLE
    ]

    if any(
        assessment.criterion_status == CriterionStatus.MISSING_EVIDENCE
        for assessment in applicable_assessments
    ):
        return PriorAuthEvaluationOutcome.BLOCKED_MISSING_EVIDENCE

    if any(
        assessment.criterion_status in {CriterionStatus.CONFLICTING_EVIDENCE, CriterionStatus.UNRESOLVED}
        or assessment.requires_escalation
        for assessment in applicable_assessments
    ):
        return PriorAuthEvaluationOutcome.ESCALATED

    if all(
        assessment.criterion_status in {CriterionStatus.SATISFIED, CriterionStatus.NOT_APPLICABLE}
        for assessment in assessments
    ):
        return PriorAuthEvaluationOutcome.READY

    raise PriorAuthEvaluationError(
        status_code=409,
        detail="Prior-auth evaluation refused because the case assessments do not support a deterministic outcome",
    )


def _set_case_control_state(
    case_header: CaseHeaderRecord,
    outcome: PriorAuthEvaluationOutcome,
) -> None:
    if outcome == PriorAuthEvaluationOutcome.READY:
        case_header.case_state = CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW
        case_header.stop_state = None
        return
    case_header.case_state = CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS
    if outcome == PriorAuthEvaluationOutcome.BLOCKED_MISSING_EVIDENCE:
        case_header.stop_state = StopStateCategory.BLOCKED_NON_TERMINAL
        return
    case_header.stop_state = StopStateCategory.ESCALATION_REQUIRED


def _set_case_refused(case_header: CaseHeaderRecord) -> None:
    case_header.case_state = CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS
    case_header.stop_state = StopStateCategory.TERMINAL_REFUSAL


def _get_or_create_artifact_header(
    session: Session,
    *,
    case_id: str,
    artifact_family: ArtifactFamily,
) -> ArtifactHeaderRecord:
    artifact_header = session.scalar(
        select(ArtifactHeaderRecord)
        .where(ArtifactHeaderRecord.case_id == case_id)
        .where(ArtifactHeaderRecord.artifact_family == artifact_family)
    )
    if artifact_header is not None:
        return artifact_header

    artifact_header = ArtifactHeaderRecord(
        artifact_id=_new_id("artifact"),
        case_id=case_id,
        artifact_family=artifact_family,
        created_at=_utcnow(),
        updated_at=_utcnow(),
    )
    session.add(artifact_header)
    session.flush()
    _add_audit_event(
        session,
        case_id=case_id,
        artifact_id=artifact_header.artifact_id,
        event_type=AuditEventType.ARTIFACT_CREATED,
        payload={"summary": f"Artifact header created for {artifact_family.value}."},
    )
    return artifact_header


def _supersede_current_versions(
    session: Session,
    *,
    case_id: str,
) -> None:
    headers = session.scalars(
        select(ArtifactHeaderRecord)
        .where(ArtifactHeaderRecord.case_id == case_id)
        .where(
            ArtifactHeaderRecord.artifact_family.in_(
                [
                    ArtifactFamily.READINESS_SUMMARY,
                    ArtifactFamily.MISSING_EVIDENCE_SUMMARY,
                ]
            )
        )
    ).all()
    now = _utcnow()
    for header in headers:
        current_version = session.scalar(
            select(ArtifactVersionRecord)
            .where(ArtifactVersionRecord.artifact_id == header.artifact_id)
            .where(ArtifactVersionRecord.lifecycle_status != ArtifactLifecycleStatus.SUPERSEDED)
            .order_by(ArtifactVersionRecord.version_number.desc())
        )
        if current_version is None:
            continue
        current_version.lifecycle_status = ArtifactLifecycleStatus.SUPERSEDED
        current_version.updated_at = now
        header.updated_at = now
        _add_audit_event(
            session,
            case_id=case_id,
            artifact_id=header.artifact_id,
            artifact_version_id=current_version.artifact_version_id,
            event_type=AuditEventType.ARTIFACT_VERSION_SUPERSEDED,
            payload={
                "summary": f"Artifact version superseded for {header.artifact_family.value}.",
                "version_number": current_version.version_number,
            },
        )


def _next_version_number(session: Session, artifact_id: str) -> int:
    latest_version = session.scalar(
        select(ArtifactVersionRecord.version_number)
        .where(ArtifactVersionRecord.artifact_id == artifact_id)
        .order_by(ArtifactVersionRecord.version_number.desc())
        .limit(1)
    )
    return 1 if latest_version is None else latest_version + 1


def _latest_superseded_version_id(session: Session, artifact_id: str) -> str | None:
    superseded_version = session.scalar(
        select(ArtifactVersionRecord)
        .where(ArtifactVersionRecord.artifact_id == artifact_id)
        .where(ArtifactVersionRecord.lifecycle_status == ArtifactLifecycleStatus.SUPERSEDED)
        .order_by(ArtifactVersionRecord.version_number.desc())
    )
    if superseded_version is None:
        return None
    return superseded_version.artifact_version_id


def _create_readiness_artifact(
    session: Session,
    *,
    case_id: str,
    policy_snapshot_id: str,
    assessments: list[_EvaluationAssessment],
) -> None:
    artifact_header = _get_or_create_artifact_header(
        session,
        case_id=case_id,
        artifact_family=ArtifactFamily.READINESS_SUMMARY,
    )
    version_number = _next_version_number(session, artifact_header.artifact_id)
    artifact_version_id = _new_id("artifact-version")
    supersedes_version_id = _latest_superseded_version_id(session, artifact_header.artifact_id)
    now = _utcnow()
    session.add(
        ArtifactVersionRecord(
            artifact_version_id=artifact_version_id,
            artifact_id=artifact_header.artifact_id,
            version_number=version_number,
            lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
            review_status=ReviewStatus.NOT_REVIEWED,
            created_by=ActorType.SYSTEM,
            supersedes_version_id=supersedes_version_id,
            created_at=now,
            updated_at=now,
        )
    )
    applicable_assessments = [
        assessment
        for assessment in assessments
        if assessment.criterion_status != CriterionStatus.NOT_APPLICABLE
    ]
    session.add(
        PriorAuthReadinessSummaryRecord(
            artifact_version_id=artifact_version_id,
            case_id=case_id,
            policy_snapshot_id=policy_snapshot_id,
            outcome=PriorAuthEvaluationOutcome.READY,
            applicable_criteria_count=len(applicable_assessments),
            satisfied_criteria_count=sum(
                1
                for assessment in applicable_assessments
                if assessment.criterion_status == CriterionStatus.SATISFIED
            ),
            not_applicable_criteria_count=sum(
                1
                for assessment in assessments
                if assessment.criterion_status == CriterionStatus.NOT_APPLICABLE
            ),
            created_at=now,
        )
    )
    session.flush()
    for assessment in assessments:
        session.add(
            PriorAuthReadinessSummaryItemRecord(
                prior_auth_readiness_summary_item_id=_new_id("readiness-item"),
                artifact_version_id=artifact_version_id,
                policy_criterion_id=assessment.policy_criterion_id,
                criterion_key=assessment.criterion_key,
                criterion_status=assessment.criterion_status,
                rationale_summary=assessment.rationale_summary,
                evidence_count=len(assessment.evidence_ledger_entry_ids),
                created_at=now,
            )
        )
    artifact_header.updated_at = now
    _add_audit_event(
        session,
        case_id=case_id,
        artifact_id=artifact_header.artifact_id,
        artifact_version_id=artifact_version_id,
        event_type=AuditEventType.ARTIFACT_VERSION_CREATED,
        payload={
            "summary": "Prior-auth readiness summary artifact version created.",
            "version_number": version_number,
        },
    )


def _create_missing_evidence_artifact(
    session: Session,
    *,
    case_id: str,
    policy_snapshot_id: str,
    assessments: list[_EvaluationAssessment],
) -> None:
    artifact_header = _get_or_create_artifact_header(
        session,
        case_id=case_id,
        artifact_family=ArtifactFamily.MISSING_EVIDENCE_SUMMARY,
    )
    version_number = _next_version_number(session, artifact_header.artifact_id)
    artifact_version_id = _new_id("artifact-version")
    supersedes_version_id = _latest_superseded_version_id(session, artifact_header.artifact_id)
    now = _utcnow()
    missing_assessments = [
        assessment
        for assessment in assessments
        if assessment.criterion_status == CriterionStatus.MISSING_EVIDENCE
    ]
    applicable_assessments = [
        assessment
        for assessment in assessments
        if assessment.criterion_status != CriterionStatus.NOT_APPLICABLE
    ]
    session.add(
        ArtifactVersionRecord(
            artifact_version_id=artifact_version_id,
            artifact_id=artifact_header.artifact_id,
            version_number=version_number,
            lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
            review_status=ReviewStatus.NOT_REVIEWED,
            created_by=ActorType.SYSTEM,
            supersedes_version_id=supersedes_version_id,
            created_at=now,
            updated_at=now,
        )
    )
    session.add(
        PriorAuthMissingEvidenceSummaryRecord(
            artifact_version_id=artifact_version_id,
            case_id=case_id,
            policy_snapshot_id=policy_snapshot_id,
            outcome=PriorAuthEvaluationOutcome.BLOCKED_MISSING_EVIDENCE,
            blocking_criteria_count=len(missing_assessments),
            applicable_criteria_count=len(applicable_assessments),
            created_at=now,
        )
    )
    session.flush()
    for assessment in missing_assessments:
        session.add(
            PriorAuthMissingEvidenceSummaryItemRecord(
                prior_auth_missing_evidence_summary_item_id=_new_id("missing-item"),
                artifact_version_id=artifact_version_id,
                policy_criterion_id=assessment.policy_criterion_id,
                criterion_key=assessment.criterion_key,
                criterion_status=assessment.criterion_status,
                rationale_summary=assessment.rationale_summary,
                requires_escalation=assessment.requires_escalation,
                evidence_count=len(assessment.evidence_ledger_entry_ids),
                created_at=now,
            )
        )
    artifact_header.updated_at = now
    _add_audit_event(
        session,
        case_id=case_id,
        artifact_id=artifact_header.artifact_id,
        artifact_version_id=artifact_version_id,
        event_type=AuditEventType.ARTIFACT_VERSION_CREATED,
        payload={
            "summary": "Prior-auth missing-evidence summary artifact version created.",
            "version_number": version_number,
        },
    )


def evaluate_prior_auth_case(session: Session, case_id: str) -> PriorAuthEvaluationResult:
    """Evaluate one prior-auth case and persist deterministic control and artifact outputs."""

    case_header = _resolve_case_or_raise(session, case_id)
    _add_audit_event(
        session,
        case_id=case_id,
        event_type=AuditEventType.PRIOR_AUTH_EVALUATION_REQUESTED,
        payload={"summary": "Prior-auth evaluation requested."},
    )

    try:
        policy_snapshot, assessments = _build_evaluation_assessments(session, case_id=case_id)
    except PriorAuthEvaluationError:
        _set_case_refused(case_header)
        session.commit()
        raise

    outcome = _determine_outcome(assessments)
    _set_case_control_state(case_header, outcome)
    _supersede_current_versions(session, case_id=case_id)

    if outcome == PriorAuthEvaluationOutcome.READY:
        _create_readiness_artifact(
            session,
            case_id=case_id,
            policy_snapshot_id=policy_snapshot.policy_snapshot_id,
            assessments=assessments,
        )
        _add_audit_event(
            session,
            case_id=case_id,
            event_type=AuditEventType.PRIOR_AUTH_EVALUATION_READY,
            payload={"summary": "Prior-auth evaluation completed as ready."},
        )
    elif outcome == PriorAuthEvaluationOutcome.BLOCKED_MISSING_EVIDENCE:
        _create_missing_evidence_artifact(
            session,
            case_id=case_id,
            policy_snapshot_id=policy_snapshot.policy_snapshot_id,
            assessments=assessments,
        )
        _add_audit_event(
            session,
            case_id=case_id,
            event_type=AuditEventType.PRIOR_AUTH_EVALUATION_BLOCKED_MISSING_EVIDENCE,
            payload={"summary": "Prior-auth evaluation blocked for missing evidence."},
        )
    else:
        _add_audit_event(
            session,
            case_id=case_id,
            event_type=AuditEventType.PRIOR_AUTH_EVALUATION_ESCALATED,
            payload={"summary": "Prior-auth evaluation escalated."},
        )

    session.commit()

    return PriorAuthEvaluationResult(
        case_id=case_id,
        outcome=outcome,
        case_state=case_header.case_state,
        stop_state=case_header.stop_state,
        readiness_summary=get_current_canonical_prior_auth_readiness_summary(session, case_id),
        missing_evidence_summary=get_current_canonical_prior_auth_missing_evidence_summary(session, case_id),
    )
