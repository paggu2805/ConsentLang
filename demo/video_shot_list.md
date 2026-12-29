# ConsentLang — 5-minute demo video shot list (Devpost Syntax Summit)

**Target length:** 4:40–4:55 (hard limit: 5:00)
**Devpost video requirements covered:**
1. *The language in action* → Shots 2–6 (real `.consent` programs executed live)
2. *Its key features* → Shots 2–9 (default deny, grants, expiration, withdrawal, conflict detection, explanations, audit, tests)
3. *How users interact with it* → Shots 2–8 (click-to-run Studio, live code editing, simulator, exports, CLI)

---

## Pre-recording setup (10 minutes)

- [ ] Close unrelated tabs/apps; open **only** the Studio and one terminal/VS Code window.
- [ ] Start the app from the project root: `py -3.11 -m streamlit run app.py`
- [ ] Open the Studio URL (e.g. `http://localhost:8502`); click **Rerun** once so the dark theme and Guided demo tab are loaded.
- [ ] Set browser zoom to **125%** (Ctrl + `+` twice) so code is legible at 1080p; hide the bookmarks bar (Ctrl + Shift + B).
- [ ] Open **Audit history** → click **Clear audit log** so the recording starts clean.
- [ ] Return to **Guided demo**, select step `1 · Default deny`.
- [ ] Recorder: OBS Studio or Windows Game Bar (`Win + Alt + R`), **1920 × 1080, 30 fps**, MP4/H.264, microphone + system audio.
- [ ] Do a 10-second test recording: check that code text is readable and voice is not clipped.
- [ ] Have `demo/demo_script.md` open off-screen as a cue sheet; keep a glass of water nearby.

---

## Shot-by-shot timeline

### Shot 1 — 0:00–0:25 · Hook and title
**Screen:** Studio landing view (Guided demo tab, step 1 selected), or a 5-second title card made from `assets/devpost_media/cover_consentlang.png`.
**Say:**
> "Privacy policies are paragraphs, not programs. ConsentLang is a domain-specific language that turns consent promises into executable, explainable rules."

**Cue:** No editing of code yet; establish the visual brand (dark teal theme, `DEFAULT DENY` badge in the sidebar).

### Shot 2 — 0:25–0:55 · Default deny → active grant ("language in action")
**Actions:**
1. Click `1 · Default deny` → point to Expected `DENY / NO_CONSENT`, Actual `DENY · NO_CONSENT`.
2. Click `2 · Active grant` → point to `ALLOW · ACTIVE_GRANT`; expand **Reasoning for the first request**.
**Say:**
> "Nothing is permitted unless explicitly granted. Here a time-bounded GRANT flips the same kind of request to ALLOW — and the numbered explanation shows exactly which event won."

### Shot 3 — 0:55–1:30 · Expiration and withdrawal (time semantics)
**Actions:**
1. Click `3 · Expiration` → `DENY · EXPIRED_GRANT`.
2. Click `4 · Withdrawal` → `DENY · WITHDRAWN`.
**Say:**
> "Dates are first-class. A grant holds on the half-open interval from grant date to expiration date; a later withdrawal overrides an unexpired grant. Every denial has a specific reason code, not just a generic false."

### Shot 4 — 1:30–2:00 · Conflict detection (static validation)
**Actions:**
1. Click `5 · Conflict` → orange **Execution blocked** badge + `POLICY CONFLICT DETECTED` with the line number.
**Say:**
> "Contradictory GRANT and DENY events on the same date and scope are rejected before any request is evaluated, with a source line number. Ambiguity never silently resolves to an arbitrary answer."

### Shot 5 — 2:00–2:45 · Full campus policy + live edit ("how users interact")
**Actions:**
1. Click `6 · Campus app` → show all four badges: `ALLOW · ACTIVE_GRANT`, `DENY · WITHDRAWN`, `DENY · EXPLICIT_DENIAL`, `DENY · NO_CONSENT`.
2. Click **Load step into Playground** → the source opens in the editor with the execution report populated.
3. In the editor, change a request date (e.g. `AT "2026-06-15"` → `AT "2026-03-01"` on the `location` request), click **Run program**, and show the decision flip.
4. Undo the edit and click **Run program** to restore the clean state.
**Say:**
> "One realistic policy produces all six reason codes. Because the editor calls the same interpreter as the CLI, I can change a date and immediately see the decision change — with metrics, a decision table, and CSV/JSON export."

### Shot 6 — 2:45–3:10 · Arbitrary-request Simulator
**Actions:**
1. Open **Simulator** tab.
2. Change the request date (or data category/purpose), click **Evaluate request**.
3. Point to the `ACCESS DECISION: ALLOW/DENY` badge, reason code, and numbered explanation.
**Say:**
> "The simulator lets anyone probe a policy with an arbitrary data category, purpose and date, returning a reason code and its full reasoning trace."

### Shot 7 — 3:10–3:30 · Policy matrix + Explanations
**Actions:**
1. Open **Policy matrix** → sweep the evaluation date once to show the grid updating.
2. Open **Explanations** → expand two requests with numbered reasoning.
**Say:**
> "The matrix shows allow/deny for every data–purpose pair on a chosen date, and the explanations tab exposes the event chain behind each decision."

### Shot 8 — 3:30–3:50 · Audit history
**Actions:**
1. Open **Audit history** → show the chronological table of decisions recorded during the demo.
2. Click **Export audit JSON** briefly (or hover to show the export buttons).
**Say:**
> "Every evaluated request lands in a local audit log that exports as CSV or JSON, so decisions can be reviewed later."

### Shot 9 — 3:50–4:25 · CLI, tests, and engine independence (technical depth)
**Screen:** Switch to terminal/VS Code showing `consentlang/grammar.lark` and the CLI.
**Commands (run live, or show pre-run output):**
```powershell
python cli.py run examples/08_campus_application.consent
python -m pytest -q        # 45 passed
```
**Say:**
> "The language engine has a formal Lark grammar, an immutable AST, a semantic analyzer and conflict linter, and a chronological evaluator — with zero Streamlit imports. The CLI and Studio call the exact same engine, and 45 tests cover the semantics."

### Shot 10 — 4:25–4:55 · Close with honest scope
**Screen:** Return to the Studio's **Guided demo** (step 6) or `assets/architecture.png`.
**Say:**
> "ConsentLang makes digital consent executable and explainable: a readable DSL, a default-deny interpreter, conflict detection and auditable decisions. It is a local deterministic simulator — it does not capture legally valid consent, verify identities, or enforce permissions in external applications. Privacy should be executable, not hidden in paragraphs."

---

## Coverage check against Devpost

| Requirement | Shots |
|---|---|
| Language in action | 2, 3, 4, 5, 6 |
| Key features | 2–9 (default deny, grants, expiration, withdrawal, conflict linter, reason codes, explanations, audit, tests) |
| How users interact with it | 2–8 (guided pills, Playground live edit, Simulator, matrix, exports) + 9 (CLI) |

## Post-production checklist

- [ ] Trim pauses between clicks; keep total runtime **under 5:00** (aim 4:40–4:55).
- [ ] Add captions or burn in short labels for key terms (`DEFAULT DENY`, `EXPIRED_GRANT`, `POLICY CONFLICT DETECTED`).
- [ ] Export 1080p MP4 (H.264); upload to YouTube (Unlisted) or Vimeo and paste the link in Devpost's video field.
- [ ] Confirm the video plays with sound and no frozen frames before submitting (deadline: **Jan 14, 2027 @ 5:00 pm PKT**).
