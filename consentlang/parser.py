"""Lexer/parser frontend for ConsentLang using Lark."""

from functools import lru_cache
from pathlib import Path

from lark import Lark, UnexpectedInput

from consentlang.errors import ConsentLangSyntaxError
from consentlang.transformer import ConsentLangTransformer

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")


@lru_cache(maxsize=1)
def get_parser() -> Lark:
    return Lark(
        GRAMMAR_PATH.read_text(encoding="utf-8"),
        parser="lalr",
        propagate_positions=True,
        keep_all_tokens=True,
        transformer=ConsentLangTransformer(),
    )


def parse(source: str, filename: str = "<input>"):
    """Parse ConsentLang source into a Program AST node."""
    try:
        return get_parser().parse(source)
    except UnexpectedInput as exc:
        line = getattr(getattr(exc, "line", None), "get", lambda _k: None)("line")
        if line is None:
            line = exc.line if isinstance(exc.line, int) else None
        snippet = source.splitlines()[line - 1].strip() if line and line <= len(source.splitlines()) else ""
        detail = f"Unexpected token in {filename}: {exc}"
        if snippet:
            detail += f"\n  {snippet}"
        raise ConsentLangSyntaxError(detail, line) from exc
