"""Unit tests for the pure classifier, including all 5 public sample cases (§7)."""

import pytest

from app.classifier import classify
from app.schemas import CaseType, Department, Severity

# (message, expected_case_type, expected_severity) from spec §7.
SAMPLE_CASES = [
    ("I sent 3000 to wrong number", CaseType.WRONG_TRANSFER, Severity.HIGH),
    ("Payment failed but balance deducted", CaseType.PAYMENT_FAILED, Severity.HIGH),
    (
        "Someone called asking my OTP, is that bKash?",
        CaseType.PHISHING_OR_SOCIAL_ENGINEERING,
        Severity.CRITICAL,
    ),
    (
        "Please refund my last transaction, I changed my mind",
        CaseType.REFUND_REQUEST,
        Severity.LOW,
    ),
    ("App crashed when I opened it", CaseType.OTHER, Severity.LOW),
]


@pytest.mark.parametrize("message,case_type,severity", SAMPLE_CASES)
def test_sample_cases(message, case_type, severity):
    result = classify(message)
    assert result["case_type"] is case_type
    assert result["severity"] is severity


def test_phishing_flags_human_review():
    result = classify("Someone called asking my OTP, is that bKash?")
    assert result["human_review_required"] is True


def test_non_critical_does_not_flag_human_review():
    result = classify("Please refund my last transaction, I changed my mind")
    assert result["human_review_required"] is False


def test_phishing_takes_priority_over_other_keywords():
    # Mentions a refund AND a phishing signal -> phishing must win (safety first).
    result = classify("They asked for my OTP and now I want a refund")
    assert result["case_type"] is CaseType.PHISHING_OR_SOCIAL_ENGINEERING


def test_wrong_transfer_outranks_refund_intent():
    result = classify("I sent 5000 taka to a wrong number, please help me get it back")
    assert result["case_type"] is CaseType.WRONG_TRANSFER
    assert result["department"] is Department.DISPUTE_RESOLUTION


def test_confidence_within_bounds_and_fallback_is_low():
    strong = classify("Payment failed but balance deducted")
    fallback = classify("App crashed when I opened it")
    assert 0.0 <= strong["confidence"] <= 1.0
    assert 0.0 <= fallback["confidence"] <= 1.0
    assert fallback["confidence"] < strong["confidence"]


def test_department_mapping_matches_spec():
    assert classify("payment failed")["department"] is Department.PAYMENTS_OPS
    assert classify("someone wants my pin")["department"] is Department.FRAUD_RISK
    assert classify("app crashed")["department"] is Department.CUSTOMER_SUPPORT
