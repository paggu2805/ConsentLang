"""Time-based expiration boundary tests."""

from datetime import date

from consentlang.constants import EXPIRED_GRANT
from tests.helpers import evaluate_consent


def test_expired_consent():
    result = evaluate_consent("GRANT", date(2026, 1, 10), date(2026, 6, 10), date(2026, 6, 15))
    assert result.decision == "DENY"
    assert result.reason == EXPIRED_GRANT


def test_expiration_date_is_exclusive():
    result = evaluate_consent("GRANT", date(2026, 1, 10), date(2026, 6, 10), date(2026, 6, 10))
    assert result.decision == "DENY"
    assert result.reason == EXPIRED_GRANT


def test_day_before_expiration_is_allowed():
    result = evaluate_consent("GRANT", date(2026, 1, 10), date(2026, 6, 10), date(2026, 6, 9))
    assert result.decision == "ALLOW"


def test_grant_boundary_date_is_allowed():
    result = evaluate_consent("GRANT", date(2026, 1, 10), date(2027, 1, 10), date(2026, 1, 10))
    assert result.decision == "ALLOW"
