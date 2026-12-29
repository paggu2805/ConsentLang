"""Core evaluator tests, including chronological ordering and campus example."""

from datetime import date
from pathlib import Path

from consentlang.constants import REQUEST_BEFORE_GRANT
from consentlang.models import AccessRequest, ConsentEvent, Policy
from consentlang.evaluator import evaluate_request
from tests.helpers import evaluate_consent, run_snippet


def test_request_before_grant_date():
    result = evaluate_consent("GRANT", date(2026, 6, 1), date(2027, 6, 1), date(2026, 5, 1))
    assert result.decision == "DENY"
    assert result.reason == REQUEST_BEFORE_GRANT


def test_latest_applicable_event_wins_by_date():
    policy = Policy(
        name="Chronological",
        data={"email": "PERSONAL"},
        purposes=["analytics"],
        events=[
            ConsentEvent("email", "analytics", "DENY", date(2026, 1, 1)),
            ConsentEvent("email", "analytics", "GRANT", date(2026, 3, 1), date(2027, 3, 1)),
            ConsentEvent("email", "analytics", "WITHDRAW", date(2026, 5, 1)),
        ],
    )
    req = AccessRequest("email", "analytics", date(2026, 4, 1))
    assert evaluate_request(policy, req).decision == "ALLOW"
    req_later = AccessRequest("email", "analytics", date(2026, 6, 1))
    assert evaluate_request(policy, req_later).reason == "WITHDRAWN"


def test_campus_application_expected_results():
    path = Path(__file__).resolve().parent.parent / "examples" / "08_campus_application.consent"
    policy, results = run_snippet(path.read_text(encoding="utf-8"))
    assert [r.decision for r in results] == ["ALLOW", "DENY", "DENY", "DENY"]
    assert [r.reason for r in results] == [
        "ACTIVE_GRANT", "WITHDRAWN", "EXPLICIT_DENIAL", "NO_CONSENT"
    ]
