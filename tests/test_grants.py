"""Grant evaluation tests."""

from datetime import date

from consentlang.constants import ACTIVE_GRANT, NO_CONSENT
from tests.helpers import evaluate_consent, run_snippet


def test_active_consent():
    result = evaluate_consent("GRANT", date(2026, 1, 10), date(2027, 1, 10), date(2026, 6, 15))
    assert result.decision == "ALLOW"
    assert result.reason == ACTIVE_GRANT


def test_purpose_scoped_consent():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA location CLASSIFICATION SENSITIVE\n'
        'PURPOSE campus_navigation\nPURPOSE advertising\n'
        'GRANT location FOR campus_navigation ON "2026-01-10" EXPIRES "2027-01-10"\n'
        'DENY location FOR advertising ON "2026-01-10"\n'
        'REQUEST location FOR campus_navigation AT "2026-06-15"\n'
        'REQUEST location FOR advertising AT "2026-06-15"'
    )
    assert [r.decision for r in results] == ["ALLOW", "DENY"]


def test_no_grant_defaults_to_deny():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\nDATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'
        'REQUEST email FOR analytics AT "2026-06-15"'
    )
    assert results[0].decision == "DENY"
    assert results[0].reason == NO_CONSENT
