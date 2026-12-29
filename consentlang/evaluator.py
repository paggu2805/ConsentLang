"""Chronological consent evaluator — default-deny, latest-applicable-event."""

from consentlang.constants import (
    ACTIVE_GRANT, EXPIRED_GRANT, EXPLICIT_DENIAL, NO_CONSENT,
    REQUEST_BEFORE_GRANT, WITHDRAWN,
)
from consentlang.errors import LanguageRuntimeError, UnknownDataError, UnknownPurposeError
from consentlang.explainer import explain_result
from consentlang.models import AccessRequest, EvaluationResult, Policy


def _build_result(policy: Policy, request: AccessRequest, decision: str,
                  reason: str, matched_event=None) -> EvaluationResult:
    result = EvaluationResult(
        request=request,
        decision=decision,
        reason=reason,
        matched_event=matched_event,
        policy_name=policy.name,
    )
    result.explanation = explain_result(result, policy)
    return result


def evaluate_request(policy: Policy, request: AccessRequest) -> EvaluationResult:
    """Evaluate one access request against the compiled policy."""
    if policy.default != "DENY":
        raise LanguageRuntimeError("Only DEFAULT DENY is supported.")
    if request.data not in policy.data:
        raise UnknownDataError(request.data, request.line)
    if request.purpose not in policy.purposes:
        raise UnknownPurposeError(request.purpose, request.line)

    matching = [
        e for e in policy.events
        if e.data == request.data and e.purpose == request.purpose
    ]
    applicable = [e for e in matching if e.on <= request.at]
    latest = max(applicable, key=lambda e: (e.on, e.line or 0)) if applicable else None

    if latest is None:
        future_grants = [e for e in matching if e.action == "GRANT" and e.on > request.at]
        reason = REQUEST_BEFORE_GRANT if future_grants else NO_CONSENT
        return _build_result(policy, request, "DENY", reason)

    if latest.action == "GRANT":
        if latest.expires is not None and request.at >= latest.expires:
            return _build_result(policy, request, "DENY", EXPIRED_GRANT, latest)
        return _build_result(policy, request, "ALLOW", ACTIVE_GRANT, latest)
    if latest.action == "DENY":
        return _build_result(policy, request, "DENY", EXPLICIT_DENIAL, latest)
    return _build_result(policy, request, "DENY", WITHDRAWN, latest)


def evaluate_policy(policy: Policy) -> list[EvaluationResult]:
    return [evaluate_request(policy, req) for req in policy.requests]
