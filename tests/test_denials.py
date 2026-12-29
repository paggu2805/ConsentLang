"""Explicit denial tests."""

from consentlang.constants import EXPLICIT_DENIAL
from tests.helpers import run_snippet


def test_explicit_denial():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA location CLASSIFICATION SENSITIVE\nPURPOSE advertising\n'
        'DENY location FOR advertising ON "2026-01-10"\n'
        'REQUEST location FOR advertising AT "2026-06-15"'
    )
    assert results[0].decision == "DENY"
    assert results[0].reason == EXPLICIT_DENIAL


def test_later_grant_overrides_denial():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA location CLASSIFICATION SENSITIVE\nPURPOSE advertising\n'
        'DENY location FOR advertising ON "2026-01-10"\n'
        'GRANT location FOR advertising ON "2026-05-01" EXPIRES "2027-05-01"\n'
        'REQUEST location FOR advertising AT "2026-06-15"'
    )
    assert results[0].decision == "ALLOW"
