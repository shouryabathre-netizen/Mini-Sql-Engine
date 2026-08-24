from __future__ import annotations

from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class Column:
    name: str
    table: str | None = None

    def display_name(self) -> str:
        return f"{self.table}.{self.name}" if self.table else self.name


@dataclass(frozen=True)
class Literal:
    value: object


Expression = Union[Column, Literal]


@dataclass(frozen=True)
class Comparison:
    left: Expression
    operator: str
    right: Expression


@dataclass(frozen=True)
class Logical:
    left: "Condition"
    operator: str
    right: "Condition"


Condition = Union[Comparison, Logical]


@dataclass(frozen=True)
class SelectItem:
    expression: Column
    alias: str | None = None


@dataclass(frozen=True)
class TableRef:
    name: str
    alias: str | None = None

    @property
    def effective_name(self) -> str:
        return self.alias or self.name


@dataclass(frozen=True)
class Join:
    table: TableRef
    left: Column
    right: Column


@dataclass(frozen=True)
class SelectQuery:
    columns: list[SelectItem]
    from_table: TableRef
    joins: list[Join]
    where: Condition | None = None
