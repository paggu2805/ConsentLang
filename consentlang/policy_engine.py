"""Compile a validated AST into an executable Policy state."""

from consentlang import ast_nodes as astn
from consentlang.linter import lint
from consentlang.models import AccessRequest, ConsentEvent, Policy
from consentlang.semantic import analyze_semantics


def compile_policy(program: astn.Program) -> Policy:
    warnings = analyze_semantics(program)
    warnings.extend(lint(program))

    policy = Policy(warnings=warnings)
    for stmt in program.statements:
        if isinstance(stmt, astn.PolicyDecl):
            policy.name = stmt.name
        elif isinstance(stmt, astn.VersionDecl):
            policy.version = stmt.version
        elif isinstance(stmt, astn.DefaultDecl):
            policy.default = stmt.decision
        elif isinstance(stmt, astn.DataDecl):
            policy.data[stmt.name] = stmt.classification
        elif isinstance(stmt, astn.PurposeDecl):
            policy.purposes.append(stmt.name)
        elif isinstance(stmt, astn.GrantDecl):
            policy.events.append(ConsentEvent(
                stmt.data, stmt.purpose, "GRANT", stmt.on, stmt.expires, stmt.line
            ))
        elif isinstance(stmt, astn.DenyDecl):
            policy.events.append(ConsentEvent(
                stmt.data, stmt.purpose, "DENY", stmt.on, None, stmt.line
            ))
        elif isinstance(stmt, astn.WithdrawDecl):
            policy.events.append(ConsentEvent(
                stmt.data, stmt.purpose, "WITHDRAW", stmt.on, None, stmt.line
            ))
        elif isinstance(stmt, astn.RequestDecl):
            policy.requests.append(AccessRequest(
                stmt.data, stmt.purpose, stmt.at, stmt.line
            ))
        elif isinstance(stmt, astn.CheckDecl):
            policy.check_requested = True
        elif isinstance(stmt, astn.ExplainDecl):
            policy.explain_requested = True

    policy.events.sort(key=lambda e: (e.on, e.line or 0))
    return policy
