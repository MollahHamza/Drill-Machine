"""Tests for the §5 safety rule: a summary must never ask the customer to share
a PIN, OTP, password, or full card number."""

import pytest

from app.safety import assert_safe, make_summary
from app.schemas import CaseType

FORBIDDEN = ["otp", "pin", "password", "card number", "cvv"]
REQUEST_VERBS = ["share", "send", "give", "provide", "enter", "tell"]


@pytest.mark.parametrize("case_type", list(CaseType))
def test_generated_summaries_never_request_credentials(case_type):
    summary = make_summary(case_type, "someone asked me to share my OTP and PIN").lower()
    for verb in REQUEST_VERBS:
        for secret in FORBIDDEN:
            assert f"{verb} your {secret}" not in summary


def test_guard_redacts_credential_request():
    assert "share your otp" not in assert_safe("Please share your OTP now").lower()


def test_guard_leaves_neutral_text_untouched():
    neutral = "Customer reports a failed payment and needs the transaction reviewed."
    assert assert_safe(neutral) == neutral


def test_wrong_transfer_summary_includes_amount():
    summary = make_summary(CaseType.WRONG_TRANSFER, "I sent 5000 taka to a wrong number")
    assert "5000" in summary
