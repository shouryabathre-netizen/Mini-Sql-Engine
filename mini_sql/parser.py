from __future__ import annotations

from .ast import (
    Column, Comparison, Condition, Join, Literal, Logical,
    SelectItem, SelectQuery, TableRef
)
from .lexer import Token, tokenize


class ParseError(ValueError):
    pass


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.i = 0

    def current(self) -> Token:
        return self.tokens[self.i]

    def peek(self, kind: str) -> bool:
        return self.current().kind == kind

    def consume(self, kind: str) -> Token:
        token = self.current()
        if token.kind != kind:
            raise ParseError(f"Expected {kind}, got {token.kind} ({token.value!r})")
        self.i += 1
        return token

    def maybe(self, kind: str) -> Token | None:
        if self.peek(kind):
            return self.consume(kind)
        return None

    def parse(self) -> SelectQuery:
        self.consume("SELECT")
        columns = self.parse_select_list()
        self.consume("FROM")
        from_table = self.parse_table_ref()

        joins: list[Join] = []
        while self.peek("JOIN") or self.peek("INNER"):
            self.maybe("INNER")
            self.consume("JOIN")
            table = self.parse_table_ref()
            self.consume("ON")
            left = self.parse_column()
            op = self.consume("OP").value
            if op != "=":
                raise ParseError("JOIN ON currently supports equality only")
            right = self.parse_column()
            joins.append(Join(table, left, right))

        where = None
        if self.maybe("WHERE"):
            where = self.parse_condition()

        self.maybe("SEMICOLON")
        self.consume("EOF")

        return SelectQuery(columns, from_table, joins, where)

    def parse_select_list(self) -> list[SelectItem]:
        if self.maybe("STAR"):
            return [SelectItem(Column("*"))]

        result = [self.parse_select_item()]
        while self.maybe("COMMA"):
            result.append(self.parse_select_item())
        return result

    def parse_select_item(self) -> SelectItem:
        column = self.parse_column()
        alias = None

        if self.maybe("AS"):
            alias = self.consume("IDENT").value
        elif self.peek("IDENT"):
            # Bare aliases are allowed when unambiguous.
            alias = self.consume("IDENT").value

        return SelectItem(column, alias)

    def parse_table_ref(self) -> TableRef:
        name = self.consume("IDENT").value
        alias = None

        if self.maybe("AS"):
            alias = self.consume("IDENT").value
        elif self.peek("IDENT"):
            alias = self.consume("IDENT").value

        return TableRef(name, alias)

    def parse_column(self) -> Column:
        first = self.consume("IDENT").value
        if self.maybe("DOT"):
            second = self.consume("IDENT").value
            return Column(second, first)
        return Column(first)

    def parse_condition(self) -> Condition:
        node = self.parse_comparison()
        while self.peek("AND") or self.peek("OR"):
            operator = self.current().value
            self.i += 1
            right = self.parse_comparison()
            node = Logical(node, operator, right)
        return node

    def parse_comparison(self) -> Comparison:
        left = self.parse_expression()
        operator = self.consume("OP").value
        right = self.parse_expression()
        return Comparison(left, operator, right)

    def parse_expression(self):
        if self.peek("IDENT"):
            return self.parse_column()
        if self.peek("NUMBER"):
            raw = self.consume("NUMBER").value
            return Literal(float(raw) if "." in raw else int(raw))
        if self.peek("STRING"):
            raw = self.consume("STRING").value
            if raw.startswith("'"):
                value = raw[1:-1].replace("''", "'")
            else:
                value = raw[1:-1]
            return Literal(value)
        raise ParseError(f"Expected column or literal, got {self.current().value!r}")


def parse(sql: str) -> SelectQuery:
    return Parser(tokenize(sql)).parse()
