# ConsentLang Architecture

```
                 .consent source
                       |
                       v
        1. Lexer / Parser (Lark, grammar.lark)
                       |
                       v
        2. AST (ast_nodes.py, transformer.py)
                       |
              +--------+--------+
              |                 |
     3. Semantic Analyzer   4. Conflict Linter
        (semantic.py)          (linter.py)
              |                 |
              +--------+--------+
                       |
                       v
        5. Policy Compiler (policy_engine.py, models.py)
                       |
                       v
        6. Chronological Evaluator (evaluator.py)
                       |
            +----------+-----------+
            |                      |
      ALLOW / DENY           Reason codes
            |                      |
            +----------+-----------+
                       |
                       v
        7. Explainability (explainer.py)
                       |
                       v
        8. Local Audit Log (audit.py)
                       |
              +--------+--------+
              |                 |
        CLI (cli.py)     Streamlit Studio (app.py)
```

## Module responsibilities

| File | Responsibility |
|---|---|
| `grammar.lark` | Formal Lark LALR grammar |
| `parser.py` | Loads grammar, converts `UnexpectedInput` to `ConsentLangSyntaxError` with line numbers |
| `ast_nodes.py` | Immutable dataclasses for each statement plus `Program` |
| `transformer.py` | Lark transformer building AST with source-line tracking and ISO date parsing |
| `models.py` | Runtime `Policy`, `ConsentEvent`, `AccessRequest`, `EvaluationResult` |
| `semantic.py` | Declaration checks, duplicate checks, date ordering, unknown data/purpose |
| `linter.py` | Same-date contradictory action detection |
| `policy_engine.py` | Compiles AST into sorted executable `Policy` state |
| `evaluator.py` | Default-deny chronological decision function |
| `explainer.py` | Numbered explanations and CLI execution report |
| `audit.py` | In-memory audit entries with JSON/CSV export |
| `report_generator.py` | DataFrame/JSON/CSV/text report helpers |
| `errors.py` | Typed error hierarchy with source-line formatting |
| `constants.py` | Keywords, classifications, reason codes |
| `cli.py` | `run`, `check`, `examples`, `explain` subcommands |
| `app.py` | Streamlit Studio; calls the same parser/compiler/evaluator |

## Key design decision

The interpreter package has **zero Streamlit imports**. The CLI and Studio are thin frontends over the same engine, so decisions cannot diverge between interfaces.
