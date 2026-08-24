from __future__ import annotations

from dataclasses import dataclass, field

from .ast import SelectQuery


@dataclass
class PlanNode:
    operation: str
    details: str = ""
    children: list["PlanNode"] = field(default_factory=list)

    def pretty(self, level: int = 0) -> str:
        prefix = "  " * level
        text = f"{prefix}{self.operation}"
        if self.details:
            text += f" [{self.details}]"
        for child in self.children:
            text += "\n" + child.pretty(level + 1)
        return text


def plan(query: SelectQuery) -> PlanNode:
    node = PlanNode("Scan", query.from_table.name)

    for join in query.joins:
        node = PlanNode(
            "HashJoin",
            f"{join.left.display_name()} = {join.right.display_name()}",
            [node, PlanNode("Scan", join.table.name)],
        )

    if query.where is not None:
        node = PlanNode("Filter", "WHERE condition", [node])

    projection = ", ".join(
        item.expression.display_name() for item in query.columns
    )
    return PlanNode("Project", projection, [node])
