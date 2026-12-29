# Security Notes

- **Default deny:** `DEFAULT DENY` is the only supported default. A missing or expired grant denies access; no permission is inferred from the absence of a denial.
- **Local execution:** v1.0 stores policies and audit logs in memory or in explicit local files. No network calls, external databases, AI APIs or telemetry are used.
- **No personal data in audit logs:** the audit log records data-category names, purposes, dates, decisions, reason codes and timestamps — not personal information. Use synthetic category names in demos.
- **Deterministic state:** chronological conflict detection prevents contradictory events on the same date and scope from executing.
- **Not an enforcement layer:** ConsentLang evaluates a policy file; it does not intercept operating-system permissions or sandbox application behaviour. Enforcement must be implemented by the host application calling the evaluator.

## Reporting issues

Please report parser or evaluation bugs with the minimal `.consent` program that reproduces them and the expected decision.
