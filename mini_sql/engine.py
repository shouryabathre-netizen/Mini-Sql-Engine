from __future__ import annotations

from pathlib import Path

from .csv_source import load_csv
from .executor import execute
from .parser import parse
from .planner import plan


class SQLEngine:
    """Small SQL engine backed by CSV files."""

    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir)
        self.tables: dict[str, list[dict[str, object]]] = {}

    def load_table(self, name: str) -> None:
        self.tables[name] = load_csv(self.data_dir / f"{name}.csv")

    def load_all(self) -> None:
        for path in self.data_dir.glob("*.csv"):
            self.tables[path.stem] = load_csv(path)

    def parse(self, sql: str):
        return parse(sql)

    def explain(self, sql: str) -> str:
        query = self.parse(sql)
        return plan(query).pretty()

    def execute(self, sql: str) -> list[dict[str, object]]:
        query = self.parse(sql)

        required = {query.from_table.name}
        required.update(join.table.name for join in query.joins)

        for table in required:
            if table not in self.tables:
                self.load_table(table)

        return execute(query, self.tables)
