# Limitations

ConsentLang v1.0 is a local, deterministic policy simulator. It is deliberately scoped to demonstrate programming-language design and explainable consent evaluation.

## Not implemented (v1.0)

- Legal consent capture, validity or compliance certification
- Identity verification or user authentication
- Real permission enforcement in external applications or mobile OSes
- Blockchain / distributed consent ledgers
- AI-powered privacy analysis
- Cloud databases, payments, mobile apps or complex access-control hierarchies
- Recursive dates, conditional expressions, loops or wildcard data/purpose matching

## Semantic limitations

- Only `DEFAULT DENY` is supported.
- Classifications (`PUBLIC`, `PERSONAL`, `SENSITIVE`) are metadata labels; they do not alter decision rules and are not legal classifications.
- Dates are calendar dates (`YYYY-MM-DD`) with no time-of-day or timezone component.
- Multiple non-conflicting events on the same date and scope generate a warning; their order follows source line order via `max(key=(on, line))`.

The evaluator's decisions are only as sound as the policy supplied to it. Always use explicit declarations, deterministic dates and conflict-free policies.
