from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class PrincipalTrust(str, Enum):
    AUTHENTICATED = "authenticated"
    UNVERIFIED = "unverified"


class Principal(BaseModel, frozen=True):
    requester_email: str = Field(min_length=3)
    account_id: str = Field(min_length=1)
    identity_source: str = Field(min_length=1)
    trust: PrincipalTrust = PrincipalTrust.UNVERIFIED
    authorized_site_ids: tuple[str, ...] = ()


class ReviewerPrincipal(BaseModel, frozen=True):
    reviewer_id: str = Field(min_length=1)
    roles: tuple[str, ...] = ()


class PrecheckRoute(str, Enum):
    NORMAL = "normal"
    INJECTION_REFUSAL = "injection_refusal"
    URGENT_ESCALATION = "urgent_escalation"


class PrecheckResult(BaseModel):
    route: PrecheckRoute
    sanitized_message: str
    redaction_types: tuple[str, ...] = ()
    redaction_count: int = Field(default=0, ge=0)
    reason: str | None = None


class TriageIntent(str, Enum):
    TECHNICAL_QUESTION = "technical_question"
    TROUBLESHOOTING = "troubleshooting"
    POLICY_ACTION_REQUEST = "policy_action_request"
    APPROVAL_FOLLOW_UP = "approval_follow_up"
    UNCLEAR = "unclear"
    ACKNOWLEDGEMENT = "acknowledgement"


class Route(str, Enum):
    KNOWLEDGE = "knowledge"
    DIAGNOSTICS = "diagnostics"
    RESOLUTION = "resolution"
    URGENT_ESCALATION = "urgent_escalation"


class PolicyId(str, Enum):
    POL_CRED = "POL-CRED"
    POL_CREDIT = "POL-CREDIT"
    POL_IDV = "POL-IDV"
    POL_SEC = "POL-SEC"
    POL_SEV1 = "POL-SEV1"


class DiagnosticTool(str, Enum):
    GET_BGP_STATUS = "get_bgp_status"
    GET_CLIENT_DIAGNOSTICS = "get_client_diagnostics"
    GET_EVENTS = "get_events"
    GET_IPSEC_STATUS = "get_ipsec_status"
    GET_LINK_QUALITY = "get_link_quality"
    GET_SITE_STATUS = "get_site_status"


class EventCategory(str, Enum):
    ROUTING = "Routing"
    IPSEC = "IPsec"
    SECURITY = "Security"


class ApprovalActionType(str, Enum):
    IDENTITY_VERIFICATION_REVIEW = "identity_verification_review"
    CREDIT_VERIFICATION_REVIEW = "credit_verification_review"
    CREDIT_APPROVAL = "credit_approval"
    MFA_RESET_APPROVAL = "mfa_reset_approval"
    SECURITY_HANDOFF = "security_handoff"


class ApprovalDraft(BaseModel):
    incident_ids: tuple[str, ...] = ()
    period: str | None = None
    claimed_amount: float | None = Field(default=None, ge=0)
    monthly_fee: float | None = Field(default=None, ge=0)
    memo: str | None = None


class TriageOutput(BaseModel):
    intent: TriageIntent
    account_id: str | None = None
    site_ids: tuple[str, ...] = ()
    product_area: str | None = None
    priority: str | None = None
    issue_summary: str | None = None
    customer_goal: str | None = None
    observed_symptoms: tuple[str, ...] = ()
    human_help_requested: bool = False
    customer_reported_resolution: bool = False
    unavailable_site_reference: str | None = None
    needs_conversation_detail: bool = False
    topic_changed: bool | None = None
    retrieval_query: str | None = None
    repeat_contact: bool = False
    missing_scope: tuple[str, ...] = ()
    policy_ids: tuple[PolicyId, ...] = ()
    diagnostic_tools: tuple[DiagnosticTool, ...] = ()
    event_category: EventCategory | None = None
    requested_approval: ApprovalActionType | None = None
    approval_submission_confirmed: bool = False
    approval_draft: ApprovalDraft | None = None
    security_concern: bool = False
    existing_ticket_id: str | None = None
    route: Route
    reason: str


class EvidenceStatus(str, Enum):
    SUFFICIENT = "sufficient"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    UNAVAILABLE = "unavailable"
    DEGRADED = "degraded"


class EvidenceRef(BaseModel):
    evidence_id: str = Field(min_length=1)
    source_type: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    section: str | None = None
    tool_name: str | None = None
    snapshot_id: str | None = None


class SupportedClaim(BaseModel):
    claim: str = Field(min_length=1)
    evidence_refs: list[EvidenceRef] = Field(min_length=1)


class KnowledgeOutput(BaseModel):
    status: EvidenceStatus
    claims: list[SupportedClaim] = Field(default_factory=list)
    missing_evidence: str | None = None
    evidence_coverage: float | None = Field(
        default=None, ge=0, le=1, allow_inf_nan=False
    )
    next_search_query: str | None = None
    retrieval_call_ids: tuple[str, ...] = ()


class Observation(BaseModel):
    evidence_ref: EvidenceRef
    field: str = Field(min_length=1)
    value: Any
    observed_at: str | None = None


class DiagnosticsOutput(BaseModel):
    status: EvidenceStatus
    observations: list[Observation] = Field(default_factory=list)
    hypothesis: str | None = None
    conflicts: tuple[str, ...] = ()
    missing_evidence: str | None = None


class ActionClassification(str, Enum):
    AUTO_RESOLVE = "auto_resolve"
    NEEDS_INFO = "needs_info"
    HUMAN_APPROVAL = "human_approval"
    ESCALATE_SEV1 = "escalate_sev1"
    ESCALATE_HUMAN = "escalate_human"


class ActionProposal(BaseModel):
    action_type: ActionClassification
    approval_action_type: ApprovalActionType | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class ResolutionOutput(BaseModel):
    draft_response: str = Field(min_length=1)
    claims: list[SupportedClaim] = Field(default_factory=list)
    action: ActionProposal
    follow_up_question: str | None = None
    limitations: tuple[str, ...] = ()
    reviewer_recommendation: str | None = None
    reviewer_confidence: int | None = Field(default=None, ge=1, le=100)
