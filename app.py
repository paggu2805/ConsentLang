"""ConsentLang Studio — interactive browser playground.

Run from the project root:
    py -3.11 -m streamlit run app.py

The Studio calls the exact same parser, semantic analyzer, policy compiler and
evaluator as cli.py. No permission logic is implemented in the UI.
"""

from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from consentlang.audit import AuditLog
from consentlang.constants import CLASSIFICATIONS, LANGUAGE_NAME, REASON_DESCRIPTIONS, VERSION
from consentlang.errors import ConsentLangError
from consentlang.evaluator import evaluate_policy, evaluate_request
from consentlang.explainer import explain_result, format_report
from consentlang.models import AccessRequest
from consentlang.parser import parse
from consentlang.policy_engine import compile_policy
from consentlang.report_generator import results_to_csv, results_to_dataframe, results_to_json

ROOT = Path(__file__).resolve().parent
EXAMPLES_DIR = ROOT / "examples"
LOGO_PATH = ROOT / "assets" / "logo.png"

st.set_page_config(page_title="ConsentLang Studio", page_icon=":material/lock:", layout="wide")

GUIDED_STEPS = [
    (
        "1 · Default deny",
        "01_basic_policy.consent",
        "No consent grant exists, so access is denied by default.",
        "DENY / NO_CONSENT",
    ),
    (
        "2 · Active grant",
        "02_consent_grant.consent",
        "A time-bounded grant covers the request date.",
        "ALLOW / ACTIVE_GRANT",
    ),
    (
        "3 · Expiration",
        "03_expired_consent.consent",
        "The request falls on or after the expiration date.",
        "DENY / EXPIRED_GRANT",
    ),
    (
        "4 · Withdrawal",
        "04_withdrawal.consent",
        "Consent was withdrawn before the request date.",
        "DENY / WITHDRAWN",
    ),
    (
        "5 · Conflict",
        "07_policy_conflict.consent",
        "Contradictory actions on the same date are rejected before execution.",
        "POLICY CONFLICT DETECTED",
    ),
    (
        "6 · Campus app",
        "08_campus_application.consent",
        "All four decision reasons in one realistic policy, with explanations.",
        "ALLOW + 3 DENY",
    ),
]


def _init_state():
    if "source" not in st.session_state:
        default = EXAMPLES_DIR / "08_campus_application.consent"
        st.session_state.source = default.read_text(encoding="utf-8") if default.exists() else ""
    if "policy" not in st.session_state:
        st.session_state.policy = None
    if "results" not in st.session_state:
        st.session_state.results = []
    if "audit" not in st.session_state:
        st.session_state.audit = AuditLog()
    if "auto_loaded" not in st.session_state:
        st.session_state.auto_loaded = False


def _load_program(source: str):
    program = parse(source)
    policy = compile_policy(program)
    results = evaluate_policy(policy)
    st.session_state.policy = policy
    st.session_state.results = results
    st.session_state.audit.record_all(results)
    return policy, results


def _decision_badge(result):
    if result.decision == "ALLOW":
        st.badge(f"ALLOW · {result.reason}", icon=":material/check_circle:", color="green")
    else:
        st.badge(f"DENY · {result.reason}", icon=":material/error:", color="red")


_init_state()

# On first visit, execute the default example so the report is populated immediately.
if not st.session_state.auto_loaded:
    st.session_state.auto_loaded = True
    try:
        _load_program(st.session_state.source)
    except ConsentLangError:
        pass

with st.sidebar:
    if LOGO_PATH.exists():
        st.logo(str(LOGO_PATH), size="small")
    st.caption(f"{LANGUAGE_NAME} v{VERSION} · local deterministic simulator")
    st.badge("DEFAULT DENY", icon=":material/lock:", color="primary")
    st.caption("No external services, identity checks or legal-compliance claims.")

st.title(f"{LANGUAGE_NAME} Studio", icon=":material/gavel:")
st.caption("Programmable digital consent · Privacy should be executable, not hidden in paragraphs.")

tabs = st.tabs([
    ":material/auto_stories: Guided demo",
    ":material/code: Playground",
    ":material/tune: Simulator",
    ":material/table_chart: Policy matrix",
    ":material/lightbulb: Explanations",
    ":material/history: Audit history",
    ":material/menu_book: Docs",
])

# ------------------------------------------------------------------ Guided demo
with tabs[0]:
    st.subheader("Five-minute guided tour", icon=":material/auto_stories:")
    st.caption("Click through each step to watch a consent policy be parsed, validated and explained.")

    selected_step = st.pills(
        "Demo step",
        [s[0] for s in GUIDED_STEPS],
        label_visibility="collapsed",
        default=GUIDED_STEPS[0][0],
        key="guided_step",
    )
    step = next(s for s in GUIDED_STEPS if s[0] == selected_step)
    _, filename, talking_point, expected = step
    step_source = (EXAMPLES_DIR / filename).read_text(encoding="utf-8")

    with st.container(border=True):
        st.markdown(f"**{talking_point}**")
        st.caption(f"Source: `examples/{filename}`")
        st.markdown(f":gray-badge[Expected] **{expected}**")

        try:
            step_program = parse(step_source, filename)
            step_policy = compile_policy(step_program)
            step_results = evaluate_policy(step_policy)
            st.markdown(":blue-badge[Actual]")
            for res in step_results:
                _decision_badge(res)
            st.code(step_source, language="text")
            st.dataframe(
                results_to_dataframe(step_results),
                width="stretch",
                alt=f"Access decisions for {filename}: {expected}",
            )
            if step_results:
                with st.expander("Reasoning for the first request", icon=":material/lightbulb:"):
                    st.code(
                        "\n".join(explain_result(step_results[0], step_policy)),
                        language="text",
                    )
        except ConsentLangError as exc:
            st.badge("Execution blocked", icon=":material/warning:", color="orange")
            st.error(str(exc), icon=":material/error:", title="Policy rejected by the validator")

        with st.container(horizontal=True, vertical_alignment="center"):
            if st.button(
                "Load step into Playground",
                type="primary",
                icon=":material/play_arrow:",
                key="load_guided_step",
            ):
                try:
                    _load_program(step_source)
                    st.session_state.source = step_source
                    st.session_state.editor = step_source
                    st.success(f"Loaded `examples/{filename}` into the Playground and audit log.")
                except ConsentLangError as exc:
                    st.error(str(exc))

# ------------------------------------------------------------------ Playground
with tabs[1]:
    col_left, col_right = st.columns([1.2, 1])
    with col_left:
        examples = sorted(EXAMPLES_DIR.glob("*.consent")) if EXAMPLES_DIR.exists() else []
        c_select, c_load = st.columns([3, 1], vertical_alignment="bottom")
        choice = c_select.selectbox("Load example", [p.name for p in examples])
        if c_load.button("Load", icon=":material/upload:", width="stretch"):
            st.session_state.source = (EXAMPLES_DIR / choice).read_text(encoding="utf-8")
            st.session_state.editor = st.session_state.source
            st.rerun()

        source = st.text_area(
            "ConsentLang source (.consent)",
            value=st.session_state.source,
            height=430,
            key="editor",
        )
        st.session_state.source = source
        run = st.button("Run program", type="primary", icon=":material/play_arrow:")
        if run:
            try:
                policy, results = _load_program(source)
                st.success(
                    f"Parsing successful · Semantic validation successful · "
                    f"{len(results)} request(s) evaluated",
                    icon=":material/check_circle:",
                )
                for warning in policy.warnings:
                    st.warning(warning)
            except ConsentLangError as exc:
                st.session_state.policy = None
                st.session_state.results = []
                st.error(str(exc), icon=":material/error:")

    with col_right:
        st.subheader("Execution report", icon=":material/terminal:")
        policy = st.session_state.policy
        results = st.session_state.results
        if policy:
            with st.container(border=True):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Policy", policy.name or "—")
                c2.metric("Data categories", len(policy.data))
                c3.metric("Purposes", len(policy.purposes))
                c4.metric("Consent events", len(policy.events))

            allowed = sum(r.decision == "ALLOW" for r in results)
            denied = len(results) - allowed
            st.markdown(
                f":green-badge[{allowed} allowed] :red-badge[{denied} denied] "
                ":gray-badge[DEFAULT DENY]"
            )
            st.code(format_report(results, policy), language="text")
            df = results_to_dataframe(results)
            if not df.empty:
                st.dataframe(
                    df,
                    width="stretch",
                    alt=f"Decision table for {policy.name}: {allowed} allowed and {denied} denied",
                )
                with st.container(horizontal=True):
                    st.download_button("Download CSV", results_to_csv(results), "consentlang_results.csv")
                    st.download_button("Download JSON", results_to_json(results), "consentlang_results.json")
        else:
            st.caption("Run a program to see the execution report. Try the Campus Application example.")

# ------------------------------------------------------------------ Simulator
with tabs[2]:
    policy = st.session_state.policy
    if not policy:
        st.info("Run a valid program in the Playground first to load a policy.")
    else:
        st.subheader("Test an arbitrary access request", icon=":material/tune:")
        c1, c2, c3 = st.columns(3)
        data_name = c1.selectbox("Data category", list(policy.data.keys()))
        purpose = c2.selectbox("Purpose", policy.purposes)
        req_date = c3.date_input("Request date", value=date(2026, 6, 15))
        if st.button("Evaluate request", type="primary", icon=":material/play_arrow:"):
            req = AccessRequest(data_name, purpose, req_date)
            try:
                result = evaluate_request(policy, req)
                st.session_state.audit.record(result)
                if result.decision == "ALLOW":
                    st.badge("ACCESS DECISION: ALLOW", icon=":material/check_circle:", color="green")
                else:
                    st.badge("ACCESS DECISION: DENY", icon=":material/error:", color="red")
                st.markdown(f"**Reason code:** `{result.reason}` — {result.reason_text}")
                st.code("\n".join(explain_result(result, policy)), language="text")
            except ConsentLangError as exc:
                st.error(str(exc), icon=":material/error:")

# ------------------------------------------------------------------ Matrix
with tabs[3]:
    policy = st.session_state.policy
    if not policy:
        st.info("Load a policy in the Playground to view the decision matrix.")
    else:
        st.subheader("Decision matrix", icon=":material/table_chart:")
        matrix_date = st.date_input("Evaluation date", value=date(2026, 6, 15), key="matrix_date")
        rows = []
        for data_name in policy.data:
            row = {"Data": data_name, "Classification": policy.data[data_name]}
            for purpose in policy.purposes:
                req = AccessRequest(data_name, purpose, matrix_date)
                row[purpose] = evaluate_request(policy, req).decision
            rows.append(row)
        st.dataframe(
            pd.DataFrame(rows).set_index("Data"),
            width="stretch",
            alt="Allow or deny decisions for every data category and purpose on the selected date",
        )
        st.caption("Each cell is evaluated by the same chronological consent evaluator used by the CLI.")

# ------------------------------------------------------------------ Explanations
with tabs[4]:
    policy = st.session_state.policy
    results = st.session_state.results
    if not results:
        st.info("Run a program with REQUEST statements to see explanations.")
    else:
        st.subheader("Explainable decisions", icon=":material/lightbulb:")
        for idx, res in enumerate(results, start=1):
            with st.expander(
                f"Request {idx}: {res.request.data} / {res.request.purpose} → {res.decision}",
                icon=":material/description:",
                expanded=(idx == 1),
            ):
                _decision_badge(res)
                st.code("\n".join(explain_result(res, policy)), language="text")

# ------------------------------------------------------------------ Audit
with tabs[5]:
    st.subheader("Local audit history", icon=":material/history:")
    audit = st.session_state.audit
    if not audit.entries:
        st.caption("No audit entries yet. Run a program or evaluate a request in the Simulator.")
    else:
        rows = [
            {
                "Data": e["request"]["data"],
                "Purpose": e["request"]["purpose"],
                "Requested at": e["request"]["at"],
                "Decision": e["decision"],
                "Reason": e["reason"],
                "Policy": e["policy"],
            }
            for e in audit.entries
        ]
        st.dataframe(
            pd.DataFrame(rows),
            width="stretch",
            alt="Chronological local audit log of evaluated access requests and reason codes",
        )
        with st.container(horizontal=True):
            st.download_button("Export audit JSON", audit.to_json(), "consentlang_audit.json")
            st.download_button("Export audit CSV", audit.to_csv(), "consentlang_audit.csv")
            if st.button("Clear audit log", icon=":material/delete:"):
                audit.clear()
                st.rerun()

# ------------------------------------------------------------------ Docs
with tabs[6]:
    st.subheader("Language reference (v1.0)", icon=":material/menu_book:")
    st.markdown(
        """
| Keyword | Purpose |
|---|---|
| `POLICY "name"` | Declare policy name |
| `VERSION "1.0"` | Declare version |
| `DEFAULT DENY` | Default permission (only supported default) |
| `DATA name CLASSIFICATION PUBLIC\\|PERSONAL\\|SENSITIVE` | Declare data category |
| `PURPOSE name` | Declare purpose category |
| `GRANT data FOR purpose ON "date" EXPIRES "date"` | Record time-bounded consent |
| `DENY data FOR purpose ON "date"` | Record explicit denial |
| `WITHDRAW data FOR purpose ON "date"` | Withdraw existing consent |
| `REQUEST data FOR purpose AT "date"` | Declare an access request |
| `CHECK ALL` / `EXPLAIN ALL` | Execute / display reasoning |

**Decision rules:** latest applicable event on or before the request date wins;
a `GRANT` is valid for `granted_on <= request_date < expires_on`;
`DENY`, `WITHDRAW`, expired grants and missing consent all result in `DENY`.
Contradictory events on the same date and scope are rejected as a policy conflict.

**Scope:** ConsentLang evaluates consent policies locally and deterministically.
It does not capture legally valid consent, verify identities or enforce permissions
in external applications.
"""
    )
    st.markdown("**Reason codes**")
    st.json(REASON_DESCRIPTIONS)
    st.markdown("**Classifications**")
    st.code(", ".join(sorted(CLASSIFICATIONS)))
