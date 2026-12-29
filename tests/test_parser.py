"""Parser and syntax error tests."""

import pytest

from consentlang.ast_nodes import (
    DataDecl, DefaultDecl, GrantDecl, PolicyDecl, PurposeDecl,
)
from consentlang.errors import ConsentLangSyntaxError
from consentlang.parser import parse
from tests.helpers import run_snippet


def test_valid_policy_declaration():
    program = parse('POLICY "My First Policy"\nDEFAULT DENY')
    assert isinstance(program.statements[0], PolicyDecl)
    assert program.statements[0].name == "My First Policy"
    assert program.statements[0].line == 1
    assert isinstance(program.statements[1], DefaultDecl)


def test_valid_data_and_purpose_declaration():
    program = parse("DATA email CLASSIFICATION PERSONAL\nPURPOSE analytics")
    assert isinstance(program.statements[0], DataDecl)
    assert program.statements[0].classification == "PERSONAL"
    assert isinstance(program.statements[1], PurposeDecl)


def test_valid_grant_instruction():
    program = parse(
        'GRANT email FOR analytics\nON "2026-01-10"\nEXPIRES "2027-01-10"'
    )
    node = program.statements[0]
    assert isinstance(node, GrantDecl)
    assert (node.data, node.purpose) == ("email", "analytics")
    assert (node.on.isoformat(), node.expires.isoformat()) == ("2026-01-10", "2027-01-10")


@pytest.mark.parametrize("source", [
    "GRANT email analytics\nON \"2026-01-10\"",           # missing FOR
    "GRANT email FOR analytics\nON \"2026-01-10\"",       # missing EXPIRES
    "POLICY 123",                                         # invalid name token
])
def test_syntax_errors(source):
    with pytest.raises(ConsentLangSyntaxError):
        parse(source)


def test_comments_are_ignored():
    _, results = run_snippet(
        '# header comment\nPOLICY "C"\nDEFAULT DENY\n'
        'DATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'
        'REQUEST email FOR analytics AT "2026-06-15"\n# trailing\n'
    )
    assert len(results) == 1
