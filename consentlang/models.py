"""Runtime data models for compiled policies, events, requests and results."""

from dataclasses import dataclass, field
from datetime import date
from typing import Any


@dataclass(frozen=True)
class ConsentEvent:
    data: str
    purpose: str
    action: str            # GRANT | DENY | WITHDRAW
    on: date
    expires: date | None = None
    line: int | None = None


@dataclass(frozen=True)
class AccessRequest:
    data: str
    purpose: str
    at: date
    line: int | None = None


@dataclass
class Policy:
    name: str = ""
    version: str = ""
    default: str = "DENY"
    data: dict[str, str] = field(default_factory=dict)
    purposes: list[str] = field(default_factory=list)
    events: list[ConsentEvent] = field(default_factory=list)
    requests: list[AccessRequest] = field(default_factory=list)
    check_requested: bool = False
    explain_requested: bool = False
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy": self.name,
            "version": self.version,
            "default": self.default,
            "data": dict(self.data),
            "purposes": list(self.purposes),
            "consent_events": [
                {
                    "data": e.data,
                    "purpose": e.purpose,
                    "action": e.action,
                    "on": e.on.isoformat(),
                    "expires": e.expires.isoformat() if e.expires else None,
                }
                for e in self.events
            ],
        }


@dataclass
class EvaluationResult:
    request: AccessRequest
    decision: str           # ALLOW | DENY
    reason: str             # reason code
    matched_event: ConsentEvent | None = None
    explanation: list[str] = field(default_factory=list)
    policy_name: str = ""

    @property
    def reason_text(self) -> str:
        from consentlang.constants import REASON_DESCRIPTIONS
        return REASON_DESCRIPTIONS.get(self.reason, self.reason)

    def to_dict(self) -> dict[str, Any]:
        return {
            "request": {
                "data": self.request.data,
                "purpose": self.request.purpose,
                "at": self.request.at.isoformat(),
            },
            "decision": self.decision,
            "reason": self.reason,
            "matched_event": (
                {
                    "action": self.matched_event.action,
                    "on": self.matched_event.on.isoformat(),
                    "expires": (
                        self.matched_event.expires.isoformat()
                        if self.matched_event.expires else None
                    ),
                }
                if self.matched_event else None
            ),
            "policy": self.policy_name,
            "explanation": list(self.explanation),
        }
