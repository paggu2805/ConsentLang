"""Reporting and export helpers (JSON, CSV, pandas DataFrame, text)."""

import json

import pandas as pd

from consentlang.explainer import format_report
from consentlang.models import EvaluationResult, Policy


def results_to_rows(results: list[EvaluationResult]) -> list[dict]:
    return [
        {
            "data": r.request.data,
            "purpose": r.request.purpose,
            "at": r.request.at.isoformat(),
            "decision": r.decision,
            "reason": r.reason,
            "policy": r.policy_name,
        }
        for r in results
    ]


def results_to_dataframe(results: list[EvaluationResult]) -> pd.DataFrame:
    return pd.DataFrame(results_to_rows(results))


def results_to_json(results: list[EvaluationResult]) -> str:
    return json.dumps([r.to_dict() for r in results], indent=2)


def results_to_csv(results: list[EvaluationResult]) -> str:
    return results_to_dataframe(results).to_csv(index=False)


def build_text_report(results: list[EvaluationResult], policy: Policy | None = None) -> str:
    return format_report(results, policy, show_explanations=True)
