"""Static semantic validation of a ConsentLang AST."""

from consentlang import ast_nodes as astn
from consentlang.constants import CLASSIFICATIONS, DEFAULT_DECISION
from consentlang.errors import (
    DuplicateDeclarationError,
    ExpirationError,
    UnknownDataError,
    UnknownPurposeError,
    ValidationError,
)


def analyze_semantics(program: astn.Program) -> list[str]:
    """Validate declarations and references; return non-fatal warnings."""
    warnings: list[str] = []
    policies = [s for s in program.statements if isinstance(s, astn.PolicyDecl)]
    defaults = [s for s in program.statements if isinstance(s, astn.DefaultDecl)]
    versions = [s for s in program.statements if isinstance(s, astn.VersionDecl)]

    if not policies:
        raise ValidationError("A POLICY declaration is required.", 1)
    if len(policies) > 1:
        raise DuplicateDeclarationError(
            "Only one POLICY declaration is allowed per program.",
            policies[1].line,
        )
    if not defaults:
        raise ValidationError("DEFAULT DENY is required.", policies[0].line)
    if len(defaults) > 1:
        raise DuplicateDeclarationError("DEFAULT is declared more than once.", defaults[1].line)
    if defaults[0].decision != DEFAULT_DECISION:
        raise ValidationError("Only DEFAULT DENY is supported in v1.0.", defaults[0].line)
    if len(versions) > 1:
        raise DuplicateDeclarationError("VERSION is declared more than once.", versions[1].line)

    declared_data: dict[str, int] = {}
    declared_purposes: dict[str, int] = {}

    for stmt in program.statements:
        if isinstance(stmt, astn.DataDecl):
            if stmt.classification not in CLASSIFICATIONS:
                raise ValidationError(
                    f"Unknown data classification: {stmt.classification}\n"
                    "Supported classifications:\n- PUBLIC\n- PERSONAL\n- SENSITIVE",
                    stmt.line,
                )
            if stmt.name in declared_data:
                raise DuplicateDeclarationError(
                    f"Data category '{stmt.name}' was already declared on line {declared_data[stmt.name]}.",
                    stmt.line,
                )
            declared_data[stmt.name] = stmt.line

        elif isinstance(stmt, astn.PurposeDecl):
            if stmt.name in declared_purposes:
                raise DuplicateDeclarationError(
                    f"Purpose '{stmt.name}' was already declared on line {declared_purposes[stmt.name]}.",
                    stmt.line,
                )
            declared_purposes[stmt.name] = stmt.line

    for stmt in program.statements:
        if isinstance(stmt, (astn.GrantDecl, astn.DenyDecl, astn.WithdrawDecl, astn.RequestDecl)):
            if stmt.data not in declared_data:
                raise UnknownDataError(stmt.data, stmt.line)
            if stmt.purpose not in declared_purposes:
                raise UnknownPurposeError(stmt.purpose, stmt.line)
        if isinstance(stmt, astn.GrantDecl) and stmt.expires is not None:
            if stmt.expires <= stmt.on:
                raise ExpirationError(
                    "The expiration date cannot be earlier than or equal to the consent grant date.",
                    stmt.line,
                )

    if not [s for s in program.statements if isinstance(s, astn.RequestDecl)]:
        warnings.append("No REQUEST statements found; use the Simulator tab to test access requests.")
    return warnings
