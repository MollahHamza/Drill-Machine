"""Core classification logic — a single pure function with no I/O so it is
trivial to unit-test and reuse outside the web layer."""

from __future__ import annotations

from typing import Optional

from . import safety
from .rules import DEPARTMENT_BY_CASE_TYPE, RULES, SEVERITY_BY_CASE_TYPE
from .schemas import CaseType, Department, Severity

# Confidence values are deterministic and derived from how strongly the message
# matched a rule (number of distinct keyword hits).
_CONF_STRONG = 0.92   # 2+ keyword hits
_CONF_SINGLE = 0.75   # exactly 1 keyword hit
_CONF_FALLBACK = 0.40  # nothing matched -> `other`


def _match_case_type(text: str) -> tuple[CaseType, int]:
    """Return the first matching case type and its keyword-hit count.

    Rules are evaluated in priority order (see ``rules.RULES``); the first rule
    with at least one keyword hit wins. Falls back to ``OTHER`` with zero hits.
    """
    for rule in RULES:
        hits = sum(1 for kw in rule.keywords if kw in text)
        if hits:
            return rule.case_type, hits
    return CaseType.OTHER, 0


def _confidence(case_type: CaseType, hits: int) -> float:
    if case_type is CaseType.OTHER:
        return _CONF_FALLBACK
    return _CONF_STRONG if hits >= 2 else _CONF_SINGLE


def classify(
    message: str,
    channel: Optional[str] = None,
    locale: Optional[str] = None,
) -> dict:
    """Classify a single ticket message into the response fields (spec §3).

    ``channel`` and ``locale`` are accepted for forward-compatibility but the
    rule set is language-agnostic, so they do not currently affect the result.
    """
    text = (message or "").lower().strip()

    case_type, hits = _match_case_type(text)
    severity: Severity = SEVERITY_BY_CASE_TYPE[case_type]
    department: Department = DEPARTMENT_BY_CASE_TYPE[case_type]

    human_review_required = (
        severity is Severity.CRITICAL
        or case_type is CaseType.PHISHING_OR_SOCIAL_ENGINEERING
    )

    return {
        "case_type": case_type,
        "severity": severity,
        "department": department,
        "agent_summary": safety.make_summary(case_type, message or ""),
        "human_review_required": human_review_required,
        "confidence": _confidence(case_type, hits),
    }
