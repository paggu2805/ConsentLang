# Error Reference

All errors inherit from `ConsentLangError` and include a 1-based source line where applicable.

| Error | Trigger | Example |
|---|---|---|
| `ConsentLangSyntaxError` | Lark parse/lex failure | `GRANT email analytics ON "2026-01-10"` (missing `FOR`) |
| `ValidationError` | Missing `POLICY` / `DEFAULT DENY`; unsupported default; invalid classification | `DATA email CLASSIFICATION UNKNOWN` |
| `UnknownDataError` | Event/request references undeclared data | `GRANT unknown_data FOR analytics ...` |
| `UnknownPurposeError` | Event/request references undeclared purpose | `GRANT email FOR unknown_purpose ...` |
| `DateValidationError` | Non-ISO or impossible date | `ON "10-01-2026"` |
| `ExpirationError` | `EXPIRES` <= `ON` | `ON "2026-05-01" EXPIRES "2026-01-01"` |
| `DuplicateDeclarationError` | Repeated `POLICY`, `VERSION`, `DATA`, `PURPOSE` | `DATA email ...` twice |
| `PolicyConflictError` | Contradictory actions on same date/scope | `GRANT` + `DENY` on `2026-05-01` |
| `LanguageRuntimeError` | Invalid runtime state (e.g. non-DENY default) | — |

## Example output

```text
ConsentLang Validation Error
Line 1:
Unknown data classification: UNKNOWN
Supported classifications:
- PUBLIC
- PERSONAL
- SENSITIVE
```

```text
POLICY CONFLICT DETECTED
Line 10:
Data: location
Purpose: analytics
Date: 2026-05-01

Two contradictory actions have been defined for the same date and scope.
Please resolve the conflict.
```
