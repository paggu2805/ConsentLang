"""Consent withdrawal and restoration tests."""

from consentlang.constants import WITHDRAWN
from tests.helpers import run_snippet


def test_withdrawal_denies_access():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA location CLASSIFICATION SENSITIVE\nPURPOSE campus_navigation\n'
        'GRANT location FOR campus_navigation ON "2026-02-01" EXPIRES "2026-12-31"\n'
        'WITHDRAW location FOR campus_navigation ON "2026-04-15"\n'
        'REQUEST location FOR campus_navigation AT "2026-06-15"'
    )
    assert results[0].decision == "DENY"
    assert results[0].reason == WITHDRAWN


def test_request_before_withdrawal_is_allowed():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA location CLASSIFICATION SENSITIVE\nPURPOSE campus_navigation\n'
        'GRANT location FOR campus_navigation ON "2026-02-01" EXPIRES "2026-12-31"\n'
        'WITHDRAW location FOR campus_navigation ON "2026-04-15"\n'
        'REQUEST location FOR campus_navigation AT "2026-03-15"'
    )
    assert results[0].decision == "ALLOW"


def test_later_grant_restores_consent():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'
        'GRANT email FOR analytics ON "2026-01-01" EXPIRES "2027-01-01"\n'
        'WITHDRAW email FOR analytics ON "2026-03-01"\n'
        'GRANT email FOR analytics ON "2026-05-01" EXPIRES "2027-05-01"\n'
        'REQUEST email FOR analytics AT "2026-06-15"'
    )
    assert results[0].decision == "ALLOW"
