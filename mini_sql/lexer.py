from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Token:
    kind: str
    value: str


_TOKEN_RE = re.compile(
    r"""
    (?P<SPACE>\s+)
    |(?P<NUMBER>\d+(?:\.\d+)?)
    |(?P<STRING>'(?:''|[^'])*'|"(?:\\.|[^"])*")
    |(?P<OP><>|!=|<=|>=|=|<|>)
    |(?P<COMMA>,)
    |(?P<DOT>\.)
    |(?P<STAR>\*)
    |(?P<SEMICOLON>;)
    |(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)
    """,
    re.VERBOSE,
)


class LexerError(ValueError):
    pass


KEYWORDS = {
    "SELECT", "FROM", "WHERE", "JOIN", "INNER", "ON",
    "AS", "AND", "OR",
}


def tokenize(sql: str) -> list[Token]:
    tokens: list[Token] = []
    pos = 0

    while pos < len(sql):
        match = _TOKEN_RE.match(sql, pos)
        if not match:
            raise LexerError(f"Unexpected character at position {pos}: {sql[pos]!r}")

        kind = match.lastgroup
        value = match.group()
        pos = match.end()

        if kind == "SPACE":
            continue

        if kind == "IDENT":
            upper = value.upper()
            if upper in KEYWORDS:
                tokens.append(Token(upper, upper))
            else:
                tokens.append(Token("IDENT", value))
        else:
            tokens.append(Token(kind, value))

    tokens.append(Token("EOF", ""))
    return tokens
