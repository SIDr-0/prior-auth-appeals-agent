from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.application.case_detail import get_case_detail
from app.application.prior_auth_evaluation import (
    PriorAuthEvaluationError,
    evaluate_prior_auth_case,
)
from app.persistence.database import get_db_session
from app.persistence.queries import list_case_headers


router = APIRouter()


class CaseHeaderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    case_id: str
    parent_case_id: str | None
    case_type: str
    workflow_family: str
    case_state: str
    stop_state: str | None
    review_status: str


class ArtifactHeaderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    artifact_id: str
    artifact_version_id: str
    case_id: str
    artifact_family: str
    lifecycle_status: str
    review_status: str
    created_by: str
    version_number: int


class AuditEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    audit_event_id: str
    case_id: str
    artifact_id: str | None
    artifact_version_id: str | None
    event_type: str
    actor_type: str
    payload: dict[str, object] | None
    created_at: datetime


class LumbarSpineMriIntakePayloadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    case_id: str
    ordered_study_label: str
    indication_summary: str
    symptom_duration_summary: str
    prior_conservative_therapy_summary: str
    neurologic_deficit_present: bool
    red_flag_indicator_summary: str
    ordering_provider_specialty: str


class SourceDocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    source_document_id: str
    case_id: str
    document_type: str
    title: str
    document_date: date | None
    content_summary: str


class PolicyCriterionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    policy_criterion_id: str
    criterion_order: int
    criterion_key: str
    description: str


class PolicySnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    policy_snapshot_id: str
    case_id: str
    policy_identifier: str
    title: str
    policy_version: str | None
    effective_date: date | None
    criteria: list[PolicyCriterionResponse]


class EvidenceLedgerEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    evidence_ledger_entry_id: str
    case_id: str
    source_document_id: str
    evidence_type: str
    fact_text: str
    provenance_locator: str
    is_verified: bool


class CaseCriterionAssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    case_criterion_assessment_id: str
    case_id: str
    policy_criterion_id: str
    criterion_status: str
    rationale_summary: str
    requires_escalation: bool
    evidence_ledger_entry_ids: list[str]


class PriorAuthReadinessCriterionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    policy_criterion_id: str
    criterion_key: str
    criterion_status: str
    rationale_summary: str
    evidence_count: int


class PriorAuthReadinessSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    artifact_id: str
    artifact_version_id: str
    case_id: str
    policy_snapshot_id: str
    outcome: str
    applicable_criteria_count: int
    satisfied_criteria_count: int
    not_applicable_criteria_count: int
    criteria: list[PriorAuthReadinessCriterionResponse]


class PriorAuthMissingEvidenceCriterionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    policy_criterion_id: str
    criterion_key: str
    criterion_status: str
    rationale_summary: str
    requires_escalation: bool
    evidence_count: int


class PriorAuthMissingEvidenceSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    artifact_id: str
    artifact_version_id: str
    case_id: str
    policy_snapshot_id: str
    outcome: str
    blocking_criteria_count: int
    applicable_criteria_count: int
    criteria: list[PriorAuthMissingEvidenceCriterionResponse]


class CaseDetailResponse(BaseModel):
    case_header: CaseHeaderResponse
    parent_case_header: CaseHeaderResponse | None
    intake_payload: LumbarSpineMriIntakePayloadResponse | None
    artifact_headers: list[ArtifactHeaderResponse]
    audit_events: list[AuditEventResponse]
    source_documents: list[SourceDocumentResponse]
    policy_snapshot: PolicySnapshotResponse | None
    evidence_ledger_entries: list[EvidenceLedgerEntryResponse]
    criterion_assessments: list[CaseCriterionAssessmentResponse]
    current_prior_auth_evaluation_outcome: str | None
    current_readiness_summary: PriorAuthReadinessSummaryResponse | None
    current_missing_evidence_summary: PriorAuthMissingEvidenceSummaryResponse | None


class PriorAuthEvaluationResponse(BaseModel):
    case_id: str
    outcome: str
    case_state: str
    stop_state: str | None
    readiness_summary: PriorAuthReadinessSummaryResponse | None
    missing_evidence_summary: PriorAuthMissingEvidenceSummaryResponse | None


@router.get("/cases", response_model=list[CaseHeaderResponse])
def get_cases(session: Session = Depends(get_db_session)) -> list[CaseHeaderResponse]:
    return [
        CaseHeaderResponse.model_validate(case_header, from_attributes=True)
        for case_header in list_case_headers(session)
    ]


@router.get("/cases/{case_id}", response_model=CaseDetailResponse)
def get_case(case_id: str, session: Session = Depends(get_db_session)) -> CaseDetailResponse:
    case_detail = get_case_detail(session, case_id)
    if case_detail is None:
        raise HTTPException(status_code=404, detail="Case not found")

    return CaseDetailResponse(
        case_header=CaseHeaderResponse.model_validate(
            case_detail.case_header,
            from_attributes=True,
        ),
        parent_case_header=(
            CaseHeaderResponse.model_validate(
                case_detail.parent_case_header,
                from_attributes=True,
            )
            if case_detail.parent_case_header is not None
            else None
        ),
        intake_payload=(
            LumbarSpineMriIntakePayloadResponse.model_validate(
                case_detail.intake_payload,
                from_attributes=True,
            )
            if case_detail.intake_payload is not None
            else None
        ),
        artifact_headers=[
            ArtifactHeaderResponse.model_validate(artifact_header, from_attributes=True)
            for artifact_header in case_detail.artifact_headers
        ],
        audit_events=[
            AuditEventResponse.model_validate(audit_event, from_attributes=True)
            for audit_event in case_detail.audit_events
        ],
        source_documents=[
            SourceDocumentResponse.model_validate(source_document, from_attributes=True)
            for source_document in case_detail.source_documents
        ],
        policy_snapshot=(
            PolicySnapshotResponse.model_validate(case_detail.policy_snapshot, from_attributes=True)
            if case_detail.policy_snapshot is not None
            else None
        ),
        evidence_ledger_entries=[
            EvidenceLedgerEntryResponse.model_validate(evidence_entry, from_attributes=True)
            for evidence_entry in case_detail.evidence_ledger_entries
        ],
        criterion_assessments=[
            CaseCriterionAssessmentResponse.model_validate(
                assessment,
                from_attributes=True,
            )
            for assessment in case_detail.criterion_assessments
        ],
        current_prior_auth_evaluation_outcome=case_detail.current_prior_auth_evaluation_outcome,
        current_readiness_summary=(
            PriorAuthReadinessSummaryResponse.model_validate(
                case_detail.current_readiness_summary,
                from_attributes=True,
            )
            if case_detail.current_readiness_summary is not None
            else None
        ),
        current_missing_evidence_summary=(
            PriorAuthMissingEvidenceSummaryResponse.model_validate(
                case_detail.current_missing_evidence_summary,
                from_attributes=True,
            )
            if case_detail.current_missing_evidence_summary is not None
            else None
        ),
    )


@router.post("/cases/{case_id}/prior-auth/evaluate", response_model=PriorAuthEvaluationResponse)
def evaluate_prior_auth_case_route(
    case_id: str,
    session: Session = Depends(get_db_session),
) -> PriorAuthEvaluationResponse:
    try:
        result = evaluate_prior_auth_case(session, case_id)
    except PriorAuthEvaluationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    return PriorAuthEvaluationResponse(
        case_id=result.case_id,
        outcome=result.outcome,
        case_state=result.case_state,
        stop_state=result.stop_state,
        readiness_summary=(
            PriorAuthReadinessSummaryResponse.model_validate(
                result.readiness_summary,
                from_attributes=True,
            )
            if result.readiness_summary is not None
            else None
        ),
        missing_evidence_summary=(
            PriorAuthMissingEvidenceSummaryResponse.model_validate(
                result.missing_evidence_summary,
                from_attributes=True,
            )
            if result.missing_evidence_summary is not None
            else None
        ),
    )
