"""Schema operations that skip what the database already has.

``init_db()`` runs ``Base.metadata.create_all()`` at application startup, so a
deployed database can already hold tables that a pending migration creates. It
never adds columns to existing tables, so each object is checked on its own.
An object is matched by name only; its definition is not compared.
"""

from typing import Any

import sqlalchemy as sa
from alembic import context, op


def _missing(kind: str, table: str, name: str) -> bool:
    if context.is_offline_mode():
        return True
    inspector = sa.inspect(op.get_bind())
    if kind == "table":
        return not inspector.has_table(table)
    existing = getattr(inspector, f"get_{kind}")(table)
    return name not in {item["name"] for item in existing}


def create_table(name: str, *elements: Any) -> None:
    if _missing("table", name, name):
        op.create_table(name, *elements)


def add_column(table: str, column: "sa.Column[Any]") -> None:
    if _missing("columns", table, column.name):
        op.add_column(table, column)


def create_index(name: str, table: str, columns: list[str]) -> None:
    if _missing("indexes", table, name):
        op.create_index(name, table, columns)


def create_unique_constraint(name: str, table: str, columns: list[str]) -> None:
    if _missing("unique_constraints", table, name):
        op.create_unique_constraint(name, table, columns)
