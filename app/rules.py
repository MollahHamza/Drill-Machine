"""Declarative classification data.

Keeping the rules as plain data (not code) makes the classifier trivial to read,
test, and extend: add a keyword to a list, or reorder a rule, without touching
logic. Rules are evaluated in list order and the first match wins, so the order
encodes priority — safety-critical phishing is checked first.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from .schemas import CaseType, Department, Severity


@dataclass(frozen=True)
class Rule:
    """A single classification rule.

    ``keywords`` are matched as case-insensitive substrings against the
    normalized message. ``case_type`` is assigned on first match.
    """

    case_type: CaseType
    keywords: List[str] = field(default_factory=list)


# Ordered by priority. Phishing is first because §5 makes it safety-critical;
# `other` is the implicit fallback handled by the classifier when nothing matches.
RULES: List[Rule] = [
    Rule(
        CaseType.PHISHING_OR_SOCIAL_ENGINEERING,
        keywords=[
            "otp",
            "one time password",
            "one-time password",
            "pin",
            "password",
            "card number",
            "cvv",
            "scam",
            "scammer",
            "phishing",
            "fraud",
            "share your",
            "give your",
            "verification code",
            "security code",
            # Bengali (locale bn/mixed)
            "ওটিপি",
            "পিন",
            "পাসওয়ার্ড",
            "প্রতারক",
        ],
    ),
    Rule(
        CaseType.WRONG_TRANSFER,
        keywords=[
            "wrong number",
            "wrong recipient",
            "wrong account",
            "wrong person",
            "sent to wrong",
            "sent to the wrong",
            "by mistake",
            "mistakenly sent",
            "wrong nagad",
            # Bengali
            "ভুল নম্বর",
            "ভুল নাম্বার",
        ],
    ),
    Rule(
        CaseType.PAYMENT_FAILED,
        keywords=[
            "payment failed",
            "transaction failed",
            "payment did not",
            "payment didn't",
            "did not go through",
            "didn't go through",
            "balance deducted",
            "balance was deducted",
            "money deducted",
            "amount deducted",
            "deducted but",
            "transaction failed but",
            # Bengali
            "পেমেন্ট ব্যর্থ",
            "কাটা হয়েছে",
        ],
    ),
    Rule(
        CaseType.REFUND_REQUEST,
        keywords=[
            "refund",
            "money back",
            "return my money",
            "changed my mind",
            "cancel my order",
            "want my money back",
            # Bengali
            "ফেরত",
            "রিফান্ড",
        ],
    ),
]


# case_type -> default severity (derived from spec §7 sample severities).
SEVERITY_BY_CASE_TYPE = {
    CaseType.PHISHING_OR_SOCIAL_ENGINEERING: Severity.CRITICAL,
    CaseType.WRONG_TRANSFER: Severity.HIGH,
    CaseType.PAYMENT_FAILED: Severity.HIGH,
    CaseType.REFUND_REQUEST: Severity.LOW,
    CaseType.OTHER: Severity.LOW,
}

# case_type -> owning team (spec §4.2).
DEPARTMENT_BY_CASE_TYPE = {
    CaseType.PHISHING_OR_SOCIAL_ENGINEERING: Department.FRAUD_RISK,
    CaseType.WRONG_TRANSFER: Department.DISPUTE_RESOLUTION,
    CaseType.PAYMENT_FAILED: Department.PAYMENTS_OPS,
    CaseType.REFUND_REQUEST: Department.CUSTOMER_SUPPORT,
    CaseType.OTHER: Department.CUSTOMER_SUPPORT,
}
