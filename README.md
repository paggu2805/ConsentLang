# ConsentLang

**A Domain-Specific Language for Programmable Digital Consent**
*Privacy should be executable, not hidden in paragraphs.*

ConsentLang is a Python 3.11 domain-specific language (DSL) for defining, validating, executing and explaining digital data-consent policies. It provides a formal Lark grammar, an AST, a static semantic analyzer, a policy conflict linter, a chronological default-deny consent evaluator, an explainability engine, a local audit log, a CLI interpreter and the **ConsentLang Studio** Streamlit playground.

> **Scope:** ConsentLang is a local, deterministic policy simulator. It evaluates consent policies but does not independently capture legally valid consent, verify identities or enforce permissions in external applications.

## Quick start

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python -m pytest -v
python cli.py run examples/08_campus_application.consent
python cli.py explain examples/08_campus_application.consent --request 3
python cli.py examples
py -3.11 -m streamlit run app.py
```

## Minimal program (`policy.consent`)

```text
POLICY "My First Policy"
DEFAULT DENY

DATA email CLASSIFICATION PERSONAL
PURPOSE analytics

GRANT email FOR analytics
ON "2026-01-10"
EXPIRES "2027-01-10"

REQUEST email FOR analytics
AT "2026-06-15"

CHECK ALL
EXPLAIN ALL
```

`python cli.py run policy.consent` reports `Decision: ALLOW` with reason `ACTIVE_GRANT` and a numbered explanation: an active consent grant exists for this data and purpose.

## Language at a glance

| Keyword | Meaning |
|---|---|
| `POLICY "name"`, `VERSION "1.0"` | Policy identity |
| `DEFAULT DENY` | Default permission (only supported default in v1.0) |
| `DATA name CLASSIFICATION PUBLIC\|PERSONAL\|SENSITIVE` | Data category declaration |
| `PURPOSE name` | Purpose declaration |
| `GRANT data FOR purpose ON "date" EXPIRES "date"` | Time-bounded consent |
| `DENY data FOR purpose ON "date"` | Explicit refusal |
| `WITHDRAW data FOR purpose ON "date"` | Withdrawal |
| `REQUEST data FOR purpose AT "date"` | Access request |
| `CHECK ALL`, `EXPLAIN ALL` | Execution and explanation directives |

**Evaluation rules:** default deny; latest applicable event on or before the request date wins; `granted_on <= request_date < expires_on` (expiration date exclusive); `DENY`, `WITHDRAW`, expired grants, requests before a grant and missing consent all deny. Contradictory `GRANT`/`DENY` or `GRANT`/`WITHDRAW` events on the same date and scope are rejected before execution.

## Architecture

```
.consent source
    -> Lark lexer/parser (grammar.lark, parser.py)
    -> AST (ast_nodes.py, transformer.py)
    -> semantic analyzer (semantic.py) + conflict linter (linter.py)
    -> policy compiler (policy_engine.py, models.py)
    -> chronological evaluator (evaluator.py)
    -> explainability (explainer.py) + local audit (audit.py)
    -> CLI (cli.py) and Streamlit Studio (app.py, same engine)
```

The Studio opens with a **Guided demo** tab: six one-click scenarios covering default deny, active grant, expiration, withdrawal, conflict detection and the full campus application. A branded dark theme is configured in `.streamlit/config.toml`; captured screenshots are in `assets/screenshots/`.

See `docs/ARCHITECTURE.md`, `docs/LANGUAGE_SPEC.md` and `demo/demo_script.md` for the 5-minute presentation walkthrough.

## Repository layout

```
consentlang/       interpreter package (grammar, parser, AST, semantic, engine, evaluator, explainer, audit)
examples/          8 .consent programs covering every v1.0 feature including an intentional conflict
tests/             45 pytest unit and integration tests
docs/              language spec, architecture, grammar, execution model, errors, quickstart, security, limitations
assets/            logo and architecture diagram
app.py             ConsentLang Studio (Streamlit)
cli.py             command-line interpreter
```

## Design principle

The language engine is completely independent of Streamlit. ConsentLang is a programming language that happens to solve a privacy problem — not a privacy application that happens to accept commands.
