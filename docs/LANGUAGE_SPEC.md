# ConsentLang Language Specification v1.0

- **Name:** ConsentLang
- **Extension:** `.consent`
- **Type:** Declarative, domain-specific language for digital consent policies
- **Implementation:** Python 3.11, Lark LALR parser, tree-walking interpreter
- **Default permission:** `DENY`
- **Execution model:** deterministic, chronological, local

## Lexical elements

- `NAME`: `/[a-zA-Z_][a-zA-Z0-9_]*/`
- `STRING`: Lark `ESCAPED_STRING` (used for policy name, version, ISO dates)
- Comments: `#` through end of line
- Whitespace (including newlines) is ignored; statements may span several lines.

## Keywords

`POLICY`, `VERSION`, `DEFAULT`, `DENY`, `DATA`, `CLASSIFICATION`, `PURPOSE`, `GRANT`, `WITHDRAW`, `ON`, `EXPIRES`, `REQUEST`, `AT`, `CHECK`, `EXPLAIN`, `FOR`, `ALL`.

## Statements

| Statement | Rule |
|---|---|
| Policy name | `POLICY "name"` — required, exactly once |
| Version | `VERSION "1.0"` — optional, at most once |
| Default | `DEFAULT DENY` — required, only supported value |
| Data category | `DATA name CLASSIFICATION PUBLIC\|PERSONAL\|SENSITIVE` |
| Purpose | `PURPOSE name` |
| Grant | `GRANT data FOR purpose ON "YYYY-MM-DD" EXPIRES "YYYY-MM-DD"` |
| Explicit denial | `DENY data FOR purpose ON "YYYY-MM-DD"` |
| Withdrawal | `WITHDRAW data FOR purpose ON "YYYY-MM-DD"` |
| Access request | `REQUEST data FOR purpose AT "YYYY-MM-DD"` |
| Execute | `CHECK ALL` |
| Explain | `EXPLAIN ALL` |

Classifications are metadata labels, not legal classifications. A purpose must be declared before use.

## Semantics

1. Exactly one `POLICY` and one `DEFAULT DENY` are required.
2. Data and purpose names must be unique; every event/request must reference declared names.
3. Dates must be valid ISO `YYYY-MM-DD`; `EXPIRES` must be strictly after `ON`.
4. Contradictory events (`GRANT` vs `DENY`, `GRANT` vs `WITHDRAW`) on the same `(data, purpose, date)` are rejected as a `PolicyConflictError` before execution.
5. Requests are evaluated against the latest event with `event.on <= request.at`. A grant is valid iff `granted_on <= request_date < expires_on`.
6. Every decision produces a reason code and a numbered explanation.
