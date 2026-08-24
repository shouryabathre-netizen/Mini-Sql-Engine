from __future__ import annotations

from .ast import Column, Comparison, Condition, Logical, Literal, SelectQuery


class ExecutionError(ValueError):
    pass


def execute(query: SelectQuery, tables: dict[str, list[dict[str, object]]]) -> list[dict[str, object]]:
    rows = _qualify_rows(
        tables[query.from_table.name],
        query.from_table.effective_name,
    )

    for join in query.joins:
        right_rows = _qualify_rows(
            tables[join.table.name],
            join.table.effective_name,
        )
        rows = _inner_join(rows, right_rows, join.left, join.right)

    if query.where is not None:
        rows = [row for row in rows if _eval_condition(query.where, row)]

    return _project(rows, query)


def _qualify_rows(rows, table_name):
    result = []
    for row in rows:
        out = dict(row)
        for key, value in row.items():
            out[f"{table_name}.{key}"] = value
        result.append(out)
    return result


def _inner_join(left_rows, right_rows, left_col: Column, right_col: Column):
    result = []

    # Build a small hash index on the right side.
    index = {}
    for row in right_rows:
        key = _value_of(right_col, row)
        index.setdefault(_hashable(key), []).append(row)

    for left in left_rows:
        key = _value_of(left_col, left)
        for right in index.get(_hashable(key), []):
            merged = dict(left)
            merged.update(right)
            result.append(merged)

    return result


def _hashable(value):
    try:
        hash(value)
        return value
    except TypeError:
        return repr(value)


def _project(rows, query: SelectQuery):
    if len(query.columns) == 1 and query.columns[0].expression.name == "*":
        # Return unqualified source columns only, while retaining useful
        # qualified columns internally.
        result = []
        for row in rows:
            clean = {}
            for key, value in row.items():
                if "." not in key:
                    clean[key] = value
            result.append(clean)
        return result

    result = []
    for row in rows:
        projected = {}
        for item in query.columns:
            value = _value_of(item.expression, row)
            name = item.alias or item.expression.display_name()
            projected[name] = value
        result.append(projected)
    return result


def _value_of(expression, row):
    if isinstance(expression, Literal):
        return expression.value

    if isinstance(expression, Column):
        if expression.name == "*":
            return row

        if expression.table:
            key = f"{expression.table}.{expression.name}"
            if key not in row:
                raise ExecutionError(f"Unknown column: {key}")
            return row[key]

        if expression.name in row:
            return row[expression.name]

        matches = [
            value for key, value in row.items()
            if key.endswith("." + expression.name)
        ]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise ExecutionError(f"Ambiguous column: {expression.name}")
        raise ExecutionError(f"Unknown column: {expression.name}")

    raise ExecutionError(f"Unsupported expression: {expression}")


def _eval_condition(condition: Condition, row) -> bool:
    if isinstance(condition, Logical):
        if condition.operator == "AND":
            return _eval_condition(condition.left, row) and _eval_condition(condition.right, row)
        return _eval_condition(condition.left, row) or _eval_condition(condition.right, row)

    left = _value_of(condition.left, row)
    right = _value_of(condition.right, row)

    try:
        if condition.operator == "=":
            return left == right
        if condition.operator in ("!=", "<>"):
            return left != right
        if condition.operator == "<":
            return left < right
        if condition.operator == "<=":
            return left <= right
        if condition.operator == ">":
            return left > right
        if condition.operator == ">=":
            return left >= right
    except TypeError as exc:
        raise ExecutionError(
            f"Cannot compare {left!r} and {right!r}"
        ) from exc

    raise ExecutionError(f"Unsupported operator: {condition.operator}")
