from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .engine import SQLEngine


def print_table(rows: list[dict]):
    if not rows:
        print("(0 rows)")
        return

    headers = list(rows[0].keys())
    widths = {
        h: max(len(str(h)), *(len(str(row.get(h, ""))) for row in rows))
        for h in headers
    }

    line = " | ".join(h.ljust(widths[h]) for h in headers)
    print(line)
    print("-+-".join("-" * widths[h] for h in headers))

    for row in rows:
        print(" | ".join(str(row.get(h, "")).ljust(widths[h]) for h in headers))

    print(f"\n({len(rows)} rows)")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Mini SQL Engine")
    parser.add_argument("--data-dir", default="data", help="Directory containing CSV tables")
    parser.add_argument("--explain", action="store_true", help="Print the query plan")
    parser.add_argument("query", nargs="*", help="SQL query")
    args = parser.parse_args(argv)

    engine = SQLEngine(Path(args.data_dir))

    if args.query:
        sql = " ".join(args.query)
    else:
        print("Mini SQL Engine. Type SQL or 'exit'.")
        while True:
            try:
                sql = input("sql> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            if sql.lower() in {"exit", "quit"}:
                return 0
            if not sql:
                continue

            try:
                if args.explain:
                    print(engine.explain(sql))
                else:
                    print_table(engine.execute(sql))
            except Exception as exc:
                print(f"Error: {exc}", file=sys.stderr)

        return 0

    try:
        if args.explain:
            print(engine.explain(sql))
        else:
            print_table(engine.execute(sql))
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
