"""ConsentLang — a domain-specific language for programmable digital consent."""

from consentlang.constants import LANGUAGE_NAME, VERSION
from consentlang.errors import ConsentLangError
from consentlang.evaluator import evaluate_policy, evaluate_request
from consentlang.explainer import explain_result, format_report
from consentlang.parser import parse
from consentlang.policy_engine import compile_policy

__version__ = VERSION
__all__ = [
    "LANGUAGE_NAME", "VERSION", "ConsentLangError",
    "parse", "compile_policy", "evaluate_request", "evaluate_policy",
    "explain_result", "format_report",
]


def run_source(source: str, filename: str = "<input>"):
    """Parse, compile and evaluate a ConsentLang program in one call."""
    program = parse(source, filename)
    policy = compile_policy(program)
    results = evaluate_policy(policy)
    return policy, results
