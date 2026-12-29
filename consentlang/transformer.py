"""Transform Lark parse trees into ConsentLang AST nodes."""

import ast
from datetime import date

from lark import Token, Transformer

from consentlang import ast_nodes as astn
from consentlang.errors import DateValidationError


def _unquote(token: Token) -> str:
    try:
        value = ast.literal_eval(str(token))
    except (SyntaxError, ValueError):
        return str(token).strip('"')
    if not isinstance(value, str):
        return str(value)
    return value


def _parse_date(raw: str, line: int, field_name: str = "date") -> date:
    try:
        return date.fromisoformat(raw)
    except ValueError as exc:
        raise DateValidationError(
            f"Invalid {field_name}: '{raw}'. Expected ISO format YYYY-MM-DD.",
            line,
        ) from exc


class ConsentLangTransformer(Transformer):
    """Produce immutable AST nodes with 1-based source line numbers."""

    def start(self, items):
        return astn.Program(line=1, statements=list(items))

    def policy_decl(self, items):
        return astn.PolicyDecl(line=items[0].line, name=_unquote(items[1]))

    def version_decl(self, items):
        return astn.VersionDecl(line=items[0].line, version=_unquote(items[1]))

    def default_decl(self, items):
        return astn.DefaultDecl(line=items[0].line, decision="DENY")

    def data_decl(self, items):
        return astn.DataDecl(
            line=items[0].line,
            name=str(items[1]),
            classification=str(items[3]),
        )

    def purpose_decl(self, items):
        return astn.PurposeDecl(line=items[0].line, name=str(items[1]))

    def grant_decl(self, items):
        line = items[0].line
        return astn.GrantDecl(
            line=line,
            data=str(items[1]),
            purpose=str(items[3]),
            on=_parse_date(_unquote(items[5]), items[4].line, "grant date"),
            expires=_parse_date(_unquote(items[7]), items[6].line, "expiration date"),
        )

    def deny_decl(self, items):
        return astn.DenyDecl(
            line=items[0].line,
            data=str(items[1]),
            purpose=str(items[3]),
            on=_parse_date(_unquote(items[5]), items[4].line, "denial date"),
        )

    def withdraw_decl(self, items):
        return astn.WithdrawDecl(
            line=items[0].line,
            data=str(items[1]),
            purpose=str(items[3]),
            on=_parse_date(_unquote(items[5]), items[4].line, "withdrawal date"),
        )

    def request_decl(self, items):
        return astn.RequestDecl(
            line=items[0].line,
            data=str(items[1]),
            purpose=str(items[3]),
            at=_parse_date(_unquote(items[5]), items[4].line, "request date"),
        )

    def check_decl(self, items):
        return astn.CheckDecl(line=items[0].line)

    def explain_decl(self, items):
        return astn.ExplainDecl(line=items[0].line)
