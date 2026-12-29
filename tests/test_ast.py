"""AST construction and line tracking."""

from datetime import date

from consentlang.ast_nodes import GrantDecl, Program
from consentlang.parser import parse


def test_program_is_ast_with_statements():
    program = parse('POLICY "P"\nDEFAULT DENY')
    assert isinstance(program, Program)
    assert len(program.statements) == 2


def test_grant_node_fields_and_line():
    src = (
        'POLICY "P"\nDEFAULT DENY\n'
        'DATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'
        'GRANT email FOR analytics\nON "2026-01-10"\nEXPIRES "2027-01-10"'
    )
    grants = [s for s in parse(src).statements if isinstance(s, GrantDecl)]
    assert len(grants) == 1
    assert grants[0].line == 5
    assert grants[0].on == date(2026, 1, 10)
    assert grants[0].expires == date(2027, 1, 10)


def test_ast_nodes_are_immutable():
    from dataclasses import FrozenInstanceError
    import pytest
    node = parse('POLICY "P"').statements[0]
    with pytest.raises(FrozenInstanceError):
        node.name = "Other"
