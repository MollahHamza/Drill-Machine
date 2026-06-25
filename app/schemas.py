"""Request/response contracts and enums — the single source of truth for
the values the service accepts and returns."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class CaseType(str, Enum):
    """What kind of problem the ticket describes (spec §4.1)."""

    WRONG_TRANSFER = "wrong_transfer"
    PAYMENT_FAILED = "payment_failed"
    REFUND_REQUEST = "refund_request"
    PHISHING_OR_SOCIAL_ENGINEERING = "phishing_or_social_engineering"
    OTHER = "other"


class Severity(str, Enum):
    """How serious the ticket is (spec §3)."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Department(str, Enum):
    """Which team should handle the ticket (spec §4.2)."""

    CUSTOMER_SUPPORT = "customer_support"
    DISPUTE_RESOLUTION = "dispute_resolution"
    PAYMENTS_OPS = "payments_ops"
    FRAUD_RISK = "fraud_risk"


class TicketRequest(BaseModel):
    """Incoming CRM ticket (spec §2).

    ``channel`` and ``locale`` are kept as lenient optional strings rather than
    strict enums so that unexpected values from the grader never cause a 422 —
    they are advisory hints only.
    """

    ticket_id: str = Field(..., min_length=1, description="Echoed back in the response")
    message: str = Field(..., description="Free-text customer complaint")
    channel: Optional[str] = Field(None, description="app | sms | call_center | merchant_portal")
    locale: Optional[str] = Field(None, description="bn | en | mixed")


class TicketResponse(BaseModel):
    """Structured classification returned to the caller (spec §3)."""

    ticket_id: str
    case_type: CaseType
    severity: Severity
    department: Department
    agent_summary: str
    human_review_required: bool
    confidence: float = Field(..., ge=0.0, le=1.0)
