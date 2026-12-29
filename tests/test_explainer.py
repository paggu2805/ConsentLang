"""Explainability and report formatting tests."""

from consentlang.explainer import explain_result, format_report
from tests.helpers import run_snippet


def test_every_decision_has_an_explanation():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'
        'GRANT email FOR analytics ON "2026-01-10" EXPIRES "2026-06-10"\n'
        'REQUEST email FOR analytics AT "2026-06-15"'
    )
    lines = explain_result(results[0])
    assert any("expired" in line.lower() for line in lines)
    assert lines[-1] == "Final decision: DENY"


def test_explanations_are_attached_to_results():
    _, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'
        'REQUEST email FOR analytics AT "2026-06-15"'
    )
    assert results[0].explanation
    assert results[0].explanation[-1] == "Final decision: DENY"
    assert results[0].to_dict()["explanation"] == results[0].explanation


def test_format_report_includes_execution_report_header():
    policy, results = run_snippet(
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'
        'REQUEST email FOR analytics AT "2026-06-15"'
    )
    text = format_report(results, policy)
    assert "CONSENTLANG EXECUTION REPORT" in text
    assert "Decision: DENY" in text
    assert "Status: Evaluation successful" in text
