"""CLI integration tests."""

from pathlib import Path

import cli

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def test_cli_run_campus_example(capsys):
    code = cli.main(["run", str(EXAMPLES / "08_campus_application.consent")])
    out = capsys.readouterr().out
    assert code == 0
    assert "Parsing successful." in out
    assert "Request 1: ALLOW" not in out  # detailed report format, not summary
    assert "Decision: ALLOW" in out
    assert "Decision: DENY" in out


def test_cli_check(capsys):
    code = cli.main(["check", str(EXAMPLES / "02_consent_grant.consent")])
    assert code == 0
    assert "Syntax: OK" in capsys.readouterr().out


def test_cli_explain(capsys):
    code = cli.main(["explain", str(EXAMPLES / "08_campus_application.consent"), "--request", "3"])
    out = capsys.readouterr().out
    assert code == 0
    assert "An explicit denial exists." in out


def test_cli_conflict_returns_error(capsys):
    code = cli.main(["run", str(EXAMPLES / "07_policy_conflict.consent")])
    assert code == 1
    assert "POLICY CONFLICT DETECTED" in capsys.readouterr().err


def test_cli_examples_list(capsys):
    assert cli.main(["examples"]) == 0
    assert "08_campus_application.consent" in capsys.readouterr().out
