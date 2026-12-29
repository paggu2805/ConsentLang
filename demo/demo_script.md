# Five-minute demonstration script

Two ways to present: the **visual guided tour** (recommended for live demos) or the **CLI walkthrough**. Both execute the exact same interpreter.

For recording the Devpost Syntax Summit demo video, see `demo/video_shot_list.md` (timed shot-by-shot checklist).

## Option A — Studio guided tour (5 minutes)

Start the app:

```powershell
py -3.11 -m streamlit run app.py
```

| Time | Show | Action / talking point |
|---|---|---|
| 0:00–0:30 | The privacy problem | Privacy policies are paragraphs, not executable code; permissions get re-implemented ad hoc and are hard to audit. |
| 0:30–1:00 | **Guided demo** step 1 · Default deny | Click `1 · Default deny`. No grant exists → `DENY / NO_CONSENT`. Nothing is allowed unless explicitly granted. |
| 1:00–1:30 | Step 2 · Active grant | Click `2 · Active grant`. `ALLOW / ACTIVE_GRANT`; expand **Reasoning for the first request** for the numbered explanation. |
| 1:30–2:00 | Step 3 · Expiration | Click `3 · Expiration`. `DENY / EXPIRED_GRANT`; the expiration date is exclusive (`granted_on <= request_date < expires_on`). |
| 2:00–2:30 | Step 4 · Withdrawal | Click `4 · Withdrawal`. `DENY / WITHDRAWN`; withdrawal overrides an unexpired grant. |
| 2:30–3:00 | Step 5 · Conflict | Click `5 · Conflict`. `POLICY CONFLICT DETECTED` blocks execution before any decision is made. |
| 3:00–3:45 | Step 6 · Campus app | Click `6 · Campus app`, then **Load step into Playground**. One policy produces all four decision reasons; edit a date and click **Run program** to watch the decision flip. |
| 3:45–4:20 | Simulator + matrix | Open **Simulator** to test an arbitrary request with an on-screen reason code; open **Policy matrix** for a data × purpose view. |
| 4:20–4:40 | Audit + tests | Open **Audit history** and export CSV/JSON. Run `python -m pytest -v` (45 tests). |
| 4:40–5:00 | Close with honest scope | Local deterministic simulator; not legal compliance, identity verification or real permission enforcement. |

## Option B — CLI walkthrough

```powershell
python cli.py examples
python cli.py check examples/02_consent_grant.consent
python cli.py run examples/02_consent_grant.consent        # ALLOW / ACTIVE_GRANT
python cli.py run examples/03_expired_consent.consent      # DENY / EXPIRED_GRANT
python cli.py run examples/04_withdrawal.consent           # DENY / WITHDRAWN
python cli.py explain examples/08_campus_application.consent --request 3
python cli.py run examples/07_policy_conflict.consent      # POLICY CONFLICT DETECTED (exit 1)
python -m pytest -v
```

Point out `consentlang/grammar.lark` and `consentlang/ast_nodes.py` when discussing the language design, and `docs/ARCHITECTURE.md` for the pipeline diagram.

## Closing statement

"ConsentLang transforms digital privacy permissions from static statements into executable rules. By combining a human-readable domain-specific language, an interpreter, chronological consent evaluation and explainable decisions, we make digital consent easier to define, simulate and audit."
