"""Policy conflict detection tests."""

import pytest

from consentlang.errors import PolicyConflictError
from tests.helpers import run_snippet

HEADER = 'POLICY "P"\nDEFAULT DENY\nDATA location CLASSIFICATION SENSITIVE\nPURPOSE analytics\n'


def test_same_date_grant_vs_deny_is_conflict():
    with pytest.raises(PolicyConflictError) as exc:
        run_snippet(
            HEADER
            + 'GRANT location FOR analytics ON "2026-05-01" EXPIRES "2027-05-01"\n'
            + 'DENY location FOR analytics ON "2026-05-01"'
        )
    assert exc.value.data == "location"
    assert str(exc.value.when) == "2026-05-01"


def test_same_date_grant_vs_withdraw_is_conflict():
    with pytest.raises(PolicyConflictError):
        run_snippet(
            HEADER
            + 'GRANT location FOR analytics ON "2026-05-01" EXPIRES "2027-05-01"\n'
            + 'WITHDRAW location FOR analytics ON "2026-05-01"'
        )


def test_different_dates_are_not_conflicts():
    policy, _ = run_snippet(
        HEADER
        + 'GRANT location FOR analytics ON "2026-05-01" EXPIRES "2027-05-01"\n'
        + 'DENY location FOR analytics ON "2026-06-01"'
    )
    assert len(policy.events) == 2


def test_later_grant_overrides_earlier_withdrawal():
    policy, results = run_snippet(
        HEADER
        + 'GRANT location FOR analytics ON "2026-01-01" EXPIRES "2027-01-01"\n'
        + 'WITHDRAW location FOR analytics ON "2026-03-01"\n'
        + 'GRANT location FOR analytics ON "2026-05-01" EXPIRES "2027-05-01"\n'
        + 'REQUEST location FOR analytics AT "2026-06-15"'
    )
    assert results[0].decision == "ALLOW"
