"""ConsentLang command-line interpreter."""

import argparse
import sys
from pathlib import Path

from consentlang.audit import AuditLog
from consentlang.constants import LANGUAGE_NAME, VERSION
from consentlang.errors import ConsentLangError
from consentlang.evaluator import evaluate_policy
from consentlang.explainer import explain_result, format_report
from consentlang.parser import parse
from consentlang.policy_engine import compile_policy

EXAMPLES_DIR = Path(__file__).resolve().parent / "examples"


def _load(path: Path):
    if not path.exists():
        raise ConsentLangError(f"Source file not found: {path}")
    return path.read_text(encoding="utf-8")


def cmd_run(args):
    source = _load(args.file)
    program = parse(source, str(args.file))
    policy = compile_policy(program)
    results = evaluate_policy(policy)

    if args.json:
        from consentlang.report_generator import results_to_json
        print(results_to_json(results))
    else:
        print(f"{LANGUAGE_NAME} Interpreter v{VERSION}\n")
        print(f"Loading source file... {args.file}")
        print("Parsing successful.")
        print("Semantic validation successful.")
        print("Policy compilation successful.\n")
        for warning in policy.warnings:
            print(f"Warning: {warning}")
        print("Evaluating requests...\n")
        print(format_report(results, policy, show_explanations=args.explain))

    if args.audit:
        log = AuditLog()
        log.record_all(results)
        Path(args.audit).write_text(log.to_json(), encoding="utf-8")
        if not args.json:
            print(f"\nAudit log written to {args.audit}")
    return 0


def cmd_check(args):
    print(f"{LANGUAGE_NAME} Interpreter v{VERSION} — check mode\n")
    source = _load(args.file)
    program = parse(source, str(args.file))
    policy = compile_policy(program)
    print(f"Syntax: OK\nSemantics: OK\nConflicts: none")
    print(f"Policy: {policy.name or '(unnamed)'}")
    print(f"Data categories: {len(policy.data)} | Purposes: {len(policy.purposes)}")
    print(f"Consent events: {len(policy.events)} | Requests: {len(policy.requests)}")
    for warning in policy.warnings:
        print(f"Warning: {warning}")
    return 0


def cmd_examples(args):
    files = sorted(EXAMPLES_DIR.glob("*.consent"))
    if not files:
        print("No example .consent files found.")
        return 0
    print(f"Available {LANGUAGE_NAME} examples:\n")
    for path in files:
        print(f"  {path.name}")
    print(f"\nRun one with: python cli.py run examples/<file>.consent")
    return 0


def cmd_explain(args):
    source = _load(args.file)
    program = parse(source, str(args.file))
    policy = compile_policy(program)
    results = evaluate_policy(policy)
    if not results:
        print("No requests found in the program.")
        return 0
    if args.request < 1 or args.request > len(results):
        raise ConsentLangError(
            f"Request index {args.request} out of range (1..{len(results)})."
        )
    res = results[args.request - 1]
    print(f"ConsentLang Explanation — Request {args.request}")
    print(f"Data: {res.request.data} | Purpose: {res.request.purpose} | Date: {res.request.at}")
    print()
    for line in explain_result(res, policy):
        print(line)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="consentlang",
        description=f"{LANGUAGE_NAME} v{VERSION} — programmable digital consent interpreter",
    )
    sub = parser.add_subparsers(dest="command")
    p_run = sub.add_parser("run", help="parse, validate and execute a .consent file")
    p_run.add_argument("file", type=Path)
    p_run.add_argument("--explain", action="store_true", help="include explanations for every result")
    p_run.add_argument("--json", action="store_true", help="emit JSON results")
    p_run.add_argument("--audit", type=Path, help="write JSON audit log to this path")
    p_run.set_defaults(func=cmd_run)

    p_check = sub.add_parser("check", help="check syntax and semantics without evaluating")
    p_check.add_argument("file", type=Path)
    p_check.set_defaults(func=cmd_check)

    p_ex = sub.add_parser("examples", help="list bundled example programs")
    p_ex.set_defaults(func=cmd_examples)

    p_exp = sub.add_parser("explain", help="show reasoning for one request")
    p_exp.add_argument("file", type=Path)
    p_exp.add_argument("--request", type=int, default=1)
    p_exp.set_defaults(func=cmd_explain)

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except ConsentLangError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
