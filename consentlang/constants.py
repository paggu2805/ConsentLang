"""ConsentLang language constants."""

LANGUAGE_NAME = "ConsentLang"
VERSION = "1.0"
FILE_EXTENSION = ".consent"

CLASSIFICATIONS = frozenset({"PUBLIC", "PERSONAL", "SENSITIVE"})
DECISIONS = frozenset({"ALLOW", "DENY"})
DEFAULT_DECISION = "DENY"

KEYWORDS = frozenset({
    "POLICY", "VERSION", "DEFAULT", "DENY", "DATA", "CLASSIFICATION",
    "PURPOSE", "GRANT", "WITHDRAW", "ON", "EXPIRES", "REQUEST",
    "AT", "CHECK", "EXPLAIN", "FOR", "ALL",
})

EVENT_ACTIONS = frozenset({"GRANT", "DENY", "WITHDRAW"})

# Reason codes attached to every evaluation result.
ACTIVE_GRANT = "ACTIVE_GRANT"
EXPLICIT_DENIAL = "EXPLICIT_DENIAL"
WITHDRAWN = "WITHDRAWN"
EXPIRED_GRANT = "EXPIRED_GRANT"
REQUEST_BEFORE_GRANT = "REQUEST_BEFORE_GRANT"
NO_CONSENT = "NO_CONSENT"

REASON_DESCRIPTIONS = {
    ACTIVE_GRANT: "An active consent grant exists for this data and purpose.",
    EXPLICIT_DENIAL: "An explicit denial exists in the policy.",
    WITHDRAWN: "Consent was withdrawn before the request date.",
    EXPIRED_GRANT: "The consent grant had expired before the request date.",
    REQUEST_BEFORE_GRANT: "The request precedes the earliest consent grant.",
    NO_CONSENT: "No applicable consent grant exists (default deny).",
}
