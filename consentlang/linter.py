"""Policy linter: conflict and quality checks beyond semantic validity."""

from consentlang import ast_nodes as astn
from consentlang.errors import PolicyConflictError

CONTRADICTORY_PAIRS = frozenset({frozenset({"GRANT", "DENY"}), frozenset({"GRANT", "WITHDRAW"})})


def _action(node) -> str:
    return node.__class__.__name__.replace("Decl", "").upper()


def detect_conflicts(events: list[astn.Node]) -> list[str]:
    """Reject contradictory actions on the same (data, purpose, date); return warnings."""
    by_scope: dict[tuple[str, str, object], list] = {}
    for event in events:
        key = (event.data, event.purpose, event.on)
        by_scope.setdefault(key, []).append(event)

    warnings: list[str] = []
    for (data, purpose, when), group in by_scope.items():
        actions = {_action(e) for e in group}
        for pair in CONTRADICTORY_PAIRS:
            if pair.issubset(actions):
                first = next(e for e in group if _action(e) in pair)
                second = next(
                    e for e in group
                    if e is not first and _action(e) in pair
                )
                raise PolicyConflictError(data, purpose, when, first.line, second.line)
        if len(group) > 1:
            warnings.append(
                f"Multiple non-conflicting events for {data}/{purpose} on {when} "
                f"(lines {', '.join(str(e.line) for e in group)})."
            )
    return warnings


def lint(program: astn.Program) -> list[str]:
    events = [
        s for s in program.statements
        if isinstance(s, (astn.GrantDecl, astn.DenyDecl, astn.WithdrawDecl))
    ]
    return detect_conflicts(events)
