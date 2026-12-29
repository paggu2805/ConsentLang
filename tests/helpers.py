"""Shared helpers for ConsentLang tests."""

from datetime import date

from consentlang.evaluator import evaluate_policy, evaluate_request
from consentlang.models import AccessRequest, ConsentEvent, Policy
from consentlang.parser import parse
from consentlang.policy_engine import compile_policy


def run_snippet(source: str):
    policy = compile_policy(parse(source))
    return policy, evaluate_policy(policy)


def evaluate_consent(action: str, granted_on: date, expires_on: date | None,
                     request_date: date, data: str = "email", purpose: str = "analytics"):
    """Direct evaluator test helper matching the language specification."""
    policy = Policy(
        name="Test",
        default="DENY",
        data={data: "PERSONAL"},
        purposes=[purpose],
        events=[ConsentEvent(data, purpose, action, granted_on, expires_on, line=1)],
    )
    req = AccessRequest(data, purpose, request_date, line=1)
    return evaluate_request(policy, req)
