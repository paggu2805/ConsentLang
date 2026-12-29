"""Human-readable explainability engine for ConsentLang decisions."""

from consentlang.constants import (
    ACTIVE_GRANT, EXPIRED_GRANT, EXPLICIT_DENIAL, NO_CONSENT,
    REQUEST_BEFORE_GRANT, WITHDRAWN,
)
from consentlang.models import EvaluationResult, Policy


def explain_result(result: EvaluationResult, policy: Policy | None = None) -> list[str]:
    """Return numbered explanation lines for a single decision."""
    req = result.request
    lines = [
        f"1. Requested data: {req.data}"
        + (f" ({policy.data[req.data]})" if policy and req.data in policy.data else ""),
        f"2. Requested purpose: {req.purpose}",
        f"3. Request date: {req.at.isoformat()}",
    ]
    step = 4
    ev = result.matched_event
    if ev is not None:
        lines.append(f"{step}. Latest applicable event: {ev.action} on {ev.on.isoformat()}")
        step += 1
        if ev.expires is not None:
            lines.append(f"{step}. Grant expires on: {ev.expires.isoformat()}")
            step += 1

    if result.reason == ACTIVE_GRANT:
        lines.append(f"{step}. An active, unexpired consent grant exists.")
    elif result.reason == EXPLICIT_DENIAL:
        lines.append(f"{step}. An explicit denial exists.")
        lines.append(f"{step + 1}. No later grant overrides that denial.")
    elif result.reason == WITHDRAWN:
        lines.append(f"{step}. Consent was withdrawn on {ev.on.isoformat() if ev else 'an earlier date'}.")
        lines.append(f"{step + 1}. No later grant restored consent.")
    elif result.reason == EXPIRED_GRANT:
        lines.append(f"{step}. Consent was granted on {ev.on.isoformat() if ev else '-'}.")
        lines.append(f"{step + 1}. Consent expired on {ev.expires.isoformat() if ev and ev.expires else '-'}.")
        lines.append(f"{step + 2}. The request was made after the expiration date.")
    elif result.reason == REQUEST_BEFORE_GRANT:
        lines.append(f"{step}. No consent event is active on the request date.")
        lines.append(f"{step + 1}. The earliest grant begins after {req.at.isoformat()}.")
    else:
        lines.append(f"{step}. No applicable consent grant exists (default deny).")

    lines.append(f"Final decision: {result.decision}")
    return lines


def format_report(results: list[EvaluationResult], policy: Policy | None = None,
                  show_explanations: bool = True) -> str:
    """Produce the CONSENTLANG EXECUTION REPORT shown by the CLI."""
    out = ["CONSENTLANG EXECUTION REPORT", ""]
    if policy:
        out.append(f"Policy: {policy.name or '(unnamed)'}"
                   + (f"  |  Version: {policy.version}" if policy.version else ""))
        out.append(f"Default: {policy.default}")
        out.append("")
    if not results:
        out.append("No access requests were evaluated.")
        out.append("Status: Evaluation successful")
        return "\n".join(out)

    for idx, res in enumerate(results, start=1):
        out.append(f"--- Request {idx} ---")
        out.append(f"Data: {res.request.data}")
        out.append(f"Purpose: {res.request.purpose}")
        out.append(f"Request date: {res.request.at.isoformat()}")
        out.append(f"Decision: {res.decision}")
        out.append(f"Reason: {res.reason}")
        if show_explanations:
            out.append("Explanation:")
            out.extend("  " + line for line in explain_result(res, policy))
        out.append("")

    out.append("Status: Evaluation successful")
    return "\n".join(out)
