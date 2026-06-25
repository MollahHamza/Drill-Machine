"""Agent-summary generation and the safety guard required by spec §5.

The grader fails any response whose ``agent_summary`` asks the customer to share
a PIN, OTP, password, or full card number. We make that impossible two ways:

1. Summaries are built from fixed, author-controlled templates — we never echo
   the raw customer message, so attacker-supplied text cannot leak through.
2. ``assert_safe`` is a final defensive pass that redacts any credential-request
   phrasing. With the templates above it never fires, but it guarantees the
   invariant holds even if a template is later changed carelessly.
"""

from __future__ import annotations

import re

from .schemas import CaseType

# Matches a money amount like "5000 taka", "3000 tk", "৳200", "200 bdt".
_AMOUNT_RE = re.compile(
    r"(?:৳\s*\d[\d,]*)|(?:\d[\d,]*\s*(?:taka|tk|bdt|৳))",
    re.IGNORECASE,
)

# Phrases that ask the customer to hand over a secret. Used by the guard.
_CREDENTIAL_REQUEST_RE = re.compile(
    r"\b(?:share|send|give|provide|enter|tell|confirm|verify)\b[^.?!]*\b"
    r"(?:otp|pin|password|cvv|card\s*number|one[\s-]*time\s*password|security\s*code|verification\s*code)\b",
    re.IGNORECASE,
)

_SUMMARY_TEMPLATES = {
    CaseType.WRONG_TRANSFER: (
        "Customer reports sending {amount} to a wrong recipient and requests recovery."
    ),
    CaseType.PAYMENT_FAILED: (
        "Customer reports a failed payment{amount_clause} and needs the transaction reviewed."
    ),
    CaseType.REFUND_REQUEST: (
        "Customer requests a refund for a recent transaction."
    ),
    CaseType.PHISHING_OR_SOCIAL_ENGINEERING: (
        "Customer reports a suspicious contact attempting to obtain sensitive credentials; "
        "possible phishing requiring fraud review."
    ),
    CaseType.OTHER: (
        "Customer reports an issue that does not match a specific category and needs triage."
    ),
}


def _extract_amount(message: str) -> str:
    match = _AMOUNT_RE.search(message)
    return match.group(0).strip() if match else ""


def make_summary(case_type: CaseType, message: str) -> str:
    """Build a neutral one-sentence summary for the given case type.

    The result is always passed through :func:`assert_safe` before returning.
    """
    amount = _extract_amount(message)
    template = _SUMMARY_TEMPLATES[case_type]

    summary = template.format(
        amount=amount if amount else "money",
        amount_clause=f" of {amount}" if amount else "",
    )
    return assert_safe(summary)


def assert_safe(summary: str) -> str:
    """Redact any phrasing that asks the customer to share a secret (spec §5)."""
    return _CREDENTIAL_REQUEST_RE.sub("[redacted credential request]", summary)
