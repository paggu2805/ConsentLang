## Inspiration

Privacy policies are written in prose for lawyers, not as executable rules for software. A single sentence like *"we may use your location for navigation unless you withdraw consent"* hides at least four distinct decisions: which data, which purpose, on which dates, and what happens when an earlier grant and a later withdrawal disagree. Most applications implement that logic as ad-hoc boolean flags scattered across services, so it is hard to inspect, hard to test, and nearly impossible to explain to the person whose data is involved.

I wanted to treat consent as a correctness-critical programming problem instead: give it a formal grammar, explicit state transitions, a deterministic evaluator, and human-readable explanations. Syntax Summit's challenge to build a domain-specific language was the perfect frame — not another privacy dashboard, but a **language** whose syntax makes the rules of consent impossible to leave implicit.

## What it does

ConsentLang is a readable DSL (`.consent` files) for defining, validating, executing and explaining digital consent policies. Programs declare classified data categories, purposes, a chronological log of consent events (`GRANT`, `DENY`, `WITHDRAW`), and access `REQUEST`s that are evaluated under `DEFAULT DENY` — the only permitted default in v1.0.

```text
POLICY "Campus Application"
VERSION "1.0"
DEFAULT DENY

DATA email CLASSIFICATION PERSONAL
DATA location CLASSIFICATION SENSITIVE
PURPOSE account_creation
PURPOSE campus_navigation

GRANT email FOR account_creation ON "2026-01-10" EXPIRES "2027-01-10"
GRANT location FOR campus_navigation ON "2026-02-01" EXPIRES "2026-12-31"
WITHDRAW location FOR campus_navigation ON "2026-04-15"

REQUEST email FOR account_creation AT "2026-06-15"
REQUEST location FOR campus_navigation AT "2026-06-15"

CHECK ALL
EXPLAIN ALL
```

The first request returns `ALLOW / ACTIVE_GRANT`; the second returns `DENY / WITHDRAWN`, with a numbered explanation tracing the winning event and why the earlier grant no longer applies.

The evaluation model is deliberately small and formal. For a request `(d, p, t)`, consider only events on `(d, p)` with `e.on ≤ t` and select the latest one `e*`. A grant is active on the half-open interval `g_on ≤ t < g_exp` (the expiration date is exclusive), so:

$$ \text{Decision}(d,p,t) = \text{ALLOW} \iff e^* = \text{GRANT}(d,p,g_{\text{on}},g_{\text{exp}}) \;\wedge\; g_{\text{on}} \le t < g_{\text{exp}} $$

Every decision carries one of six reason codes: five denial reasons — `NO_CONSENT`, `EXPLICIT_DENIAL`, `WITHDRAWN`, `EXPIRED_GRANT`, `REQUEST_BEFORE_GRANT` — plus `ACTIVE_GRANT` for allow. Before any evaluation, a static linter rejects contradictory `GRANT`/`DENY` or `GRANT`/`WITHDRAW` actions on the same date and scope with `POLICY CONFLICT DETECTED`, so ambiguous policies never silently produce an arbitrary answer.

## How I built it

The interpreter is a 15-module Python 3.11 package with **zero Streamlit imports**:

```text
.consent source
  -> Lark LALR lexer/parser (grammar.lark, parser.py)
  -> immutable AST dataclasses with source-line tracking (ast_nodes.py, transformer.py)
  -> semantic analyzer (semantic.py) + same-date conflict linter (linter.py)
  -> policy compiler (policy_engine.py, models.py)
  -> chronological default-deny evaluator (evaluator.py)
  -> explainer (explainer.py) + local audit log with CSV/JSON export (audit.py)
  -> CLI (cli.py) and Streamlit Studio (app.py), both calling the same engine
```

Typed errors report line numbers, semantic analysis catches undeclared data/purposes, invalid classifications, duplicates and reversed date ranges, and `CHECK ALL` / `EXPLAIN ALL` are first-class execution directives rather than UI features. On top of that engine I built two thin frontends: a CLI (`run`, `check`, `explain`, `examples`) and **ConsentLang Studio**, a browser playground with a six-step guided tour, source editor, arbitrary-request simulator, data × purpose decision matrix, explanations, and exportable audit history.

To validate the implementation I wrote 8 example programs covering every v1.0 feature (including an intentional conflict), 45 Pytest unit and integration tests, and 8 documentation files spanning language spec, grammar, execution model, architecture and limitations.

## Challenges we ran into

- **Making "latest event wins" sound.** Chronological precedence interacts subtly with expirations, withdrawals and requests before the first grant. I encoded the half-open validity interval explicitly and turned each edge case into a named reason code and a test, rather than letting denials collapse into a generic `False`.
- **Catching contradictions before execution.** Two contradictory events on the same date and scope cannot be resolved chronologically; detecting them statically in a dedicated linter (with line numbers) was essential to keeping the evaluator deterministic.
- **Keeping the language independent of the UI.** The Studio is convenient for demos, but a DSL should be usable from scripts and tests. Enforcing no Streamlit imports inside the interpreter package kept CLI and Studio decisions identical and made the 45-test suite fast and self-contained.
- **Staying honest about scope.** ConsentLang is a local, deterministic policy simulator: it does not capture legally valid consent, verify identities, or enforce permissions inside external applications. Documenting that boundary clearly shaped the language's design and its error messages.

## Accomplishments that we're proud of

- A **complete, self-contained language implementation**: formal Lark LALR grammar, immutable AST, static semantic analyzer, conflict linter, compiler, chronological interpreter, explainer and audit log — with zero external services or APIs.
- **45 passing Pytest tests** across 8 example programs covering grants, expirations, withdrawals, explicit denials, conflict rejection, CLI behavior and explanations.
- **One engine, two frontends:** a CLI and a polished Streamlit Studio with a six-step guided tour, live editor, arbitrary-request simulator, decision matrix and CSV/JSON audit export — guaranteed not to diverge because neither UI contains permission logic.
- **Explainability as a first-class language feature:** every ALLOW and DENY returns a reason code plus a numbered trace of the winning event.

## What we learned

Designing a small language forces every ambiguity in the problem domain into the open. Writing the grammar, the AST and the tests first made the semantics sharper than any amount of prose would have; building the Studio last — as a pure consumer of the interpreter — proved the engine was genuinely reusable. Most of all, I learned that explainability is a language feature: once reason codes and event traces are part of the evaluation result, auditability comes for free instead of being bolted on later.

## What's next for ConsentLang

Future versions could add conditional predicates, purpose hierarchies, delegation, and an import/export format for real policy registries. For v1.0 the focus is a complete, well-tested, understandable language that makes consent decisions *executable and explainable* rather than hidden in paragraphs.
