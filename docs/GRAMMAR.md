# ConsentLang Grammar

Source: `consentlang/grammar.lark` (Lark LALR, `keep_all_tokens=True`, `propagate_positions=True`).

```lark
start: statement*

?statement: policy_decl | version_decl | default_decl
          | data_decl | purpose_decl
          | grant_decl | deny_decl | withdraw_decl
          | request_decl | check_decl | explain_decl

policy_decl:   "POLICY" STRING
version_decl:  "VERSION" STRING
default_decl:  "DEFAULT" "DENY"
data_decl:     "DATA" NAME "CLASSIFICATION" NAME
purpose_decl:  "PURPOSE" NAME

grant_decl:    "GRANT" NAME "FOR" NAME "ON" STRING "EXPIRES" STRING
deny_decl:     "DENY" NAME "FOR" NAME "ON" STRING
withdraw_decl: "WITHDRAW" NAME "FOR" NAME "ON" STRING
request_decl:  "REQUEST" NAME "FOR" NAME "AT" STRING

check_decl:    "CHECK" "ALL"
explain_decl:  "EXPLAIN" "ALL"

NAME: /[a-zA-Z_][a-zA-Z0-9_]*/
STRING: ESCAPED_STRING

%import common.ESCAPED_STRING
%import common.WS
%ignore WS
%ignore /#[^\n]*/
```

## Why `CLASSIFICATION NAME`?

Using `NAME` for the classification token lets the semantic analyzer produce the documented, actionable error (`Unknown data classification: UNKNOWN` plus the supported list) with a line number instead of a generic lexer rejection. Valid values are enforced in `semantic.py` against `constants.CLASSIFICATIONS`.

## Position tracking

`propagate_positions=True` attaches `meta.line` to each rule; `keep_all_tokens=True` preserves keyword tokens so the transformer can read the exact statement start line from `items[0].line`.
