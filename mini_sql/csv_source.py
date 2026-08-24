from __future__ import annotations

import csv
from pathlib import Path


class CSVError(ValueError):
    pass


def load_csv(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        raise CSVError(f"CSV file not found: {path}")

    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise CSVError(f"CSV has no header: {path}")

        rows = []
        for raw in reader:
            rows.append({
                key: infer_value(value)
                for key, value in raw.items()
                if key is not None
            })
        return rows


def infer_value(value: str) -> object:
    value = value.strip()
    if value == "":
        return ""

    try:
        return int(value)
    except ValueError:
        pass

    try:
        return float(value)
    except ValueError:
        return value
