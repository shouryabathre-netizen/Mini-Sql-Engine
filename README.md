# Mini SQL Engine

A small educational SQL engine written in Python that parses and executes a useful subset of SQL over CSV files.

## Features

- `SELECT` with column lists and `*`
- `FROM`
- `WHERE` with `=`, `!=`, `<`, `<=`, `>`, `>=`
- `AND` / `OR`
- `INNER JOIN ... ON`
- Column aliases
- String and numeric literals
- Basic query planning
- Relational-algebra-style execution
- CSV loading
- CLI
- Unit tests

## Project structure

```text
mini-sql-engine/
├── mini_sql/
│   ├── __init__.py
│   ├── ast.py
│   ├── lexer.py
│   ├── parser.py
│   ├── planner.py
│   ├── executor.py
│   ├── csv_source.py
│   ├── engine.py
│   └── cli.py
├── data/
│   ├── users.csv
│   └── orders.csv
├── tests/
│   └── test_engine.py
├── examples/
│   └── queries.sql
├── .gitignore
├── LICENSE
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.10+

No third-party runtime dependencies are required.

## Run

From the project directory:

```bash
python -m mini_sql.cli --data-dir data
```

Then try:

```sql
SELECT * FROM users;
```

```sql
SELECT name, age FROM users WHERE age >= 18;
```

```sql
SELECT users.name, orders.amount
FROM users
JOIN orders ON users.id = orders.user_id
WHERE orders.amount > 100;
```

You can also execute a query directly:

```bash
python -m mini_sql.cli --data-dir data \
  "SELECT name FROM users WHERE age >= 18"
```

## Supported SQL

### SELECT

```sql
SELECT *
FROM users;
```

```sql
SELECT name, age
FROM users;
```

### WHERE

```sql
SELECT name
FROM users
WHERE age >= 18;
```

Multiple conditions:

```sql
SELECT name
FROM users
WHERE age >= 18 AND city = 'Delhi';
```

### JOIN

```sql
SELECT users.name, orders.amount
FROM users
JOIN orders ON users.id = orders.user_id;
```

### Aliases

```sql
SELECT u.name, o.amount
FROM users AS u
JOIN orders AS o ON u.id = o.user_id;
```

## Architecture

The engine follows a simplified database pipeline:

```text
SQL
 │
 ▼
Lexer
 │
 ▼
Parser
 │
 ▼
AST
 │
 ▼
Query Planner
 │
 ▼
Logical/physical plan
 │
 ▼
Executor
 │
 ▼
CSV rows
```

The planner currently produces a simple plan consisting of:

```text
Scan
  ↓
Join (if needed)
  ↓
Filter (if needed)
  ↓
Project
```

This is intentionally small rather than production-grade. A real database would add statistics, indexes, cost-based optimization, type systems, transactions, concurrency control, and much more.

## Why this project?

This project demonstrates the core idea behind relational databases: SQL is a declarative language. The user describes **what** data they want, and the database transforms that request into operations such as scanning, filtering, joining, and projecting rows.

## Testing

```bash
python -m unittest discover -s tests -v
```

## License

MIT
