"""
Central SQL schema description for Bin‑Scan.

* `SCHEMA` maps table‑name → CREATE TABLE template.
* Use `{prefix}` inside every statement so callers can
  build either the in‑memory DB (“” prefix) or an attached
  DB (“disk_db.” prefix) without rewriting the SQL.
"""
from __future__ import annotations
from collections.abc import Iterable
from sqlite3 import Cursor


SCHEMA: dict[str, str] = {
    "Project": """
        CREATE TABLE IF NOT EXISTS {prefix}Project (
            project_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name   TEXT    NOT NULL,
            project_version TEXT,
            project_purl   TEXT
        );
    """,

    "Binary": """
        CREATE TABLE IF NOT EXISTS {prefix}Binary (
            binary_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER,
            binary_name TEXT NOT NULL
        );
    """,

    "System_calls": """
        CREATE TABLE IF NOT EXISTS {prefix}System_calls (
            system_call_id INTEGER PRIMARY KEY AUTOINCREMENT,
            description    TEXT
        );
    """,

    "System_calls_link": """
        CREATE TABLE IF NOT EXISTS {prefix}System_calls_link (
            binary_id      INTEGER,
            system_call_id INTEGER,
            FOREIGN KEY(binary_id)      REFERENCES Binary(binary_id),
            FOREIGN KEY(system_call_id) REFERENCES System_calls(system_call_id)
        );
    """,

    "Symbol_names": """
        CREATE TABLE IF NOT EXISTS {prefix}Symbol_names (
            symbol_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol_name VARCHAR(200) UNIQUE
        );
    """,

    "Symbol_names_more": """
        CREATE TABLE IF NOT EXISTS {prefix}Symbol_names_more (
            symbol_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol_name VARCHAR(200) UNIQUE,
            function_data TEXT,
            function_hash VARCHAR(128),
            fuzzy_hash TEXT
        );
    """,

    "Binary_symbols_link": """
        CREATE TABLE IF NOT EXISTS {prefix}Binary_symbols_link (
            binary_id INTEGER,
            symbol_id INTEGER,
            FOREIGN KEY(binary_id) REFERENCES Binary(binary_id),
            FOREIGN KEY(symbol_id) REFERENCES Symbol_names(symbol_id)
        );
    """,

    "Protection_bit": """
        CREATE TABLE IF NOT EXISTS {prefix}Protection_bit (
            protection_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            protection_name TEXT
        );
    """,

    "Binary_protection": """
        CREATE TABLE IF NOT EXISTS {prefix}Binary_protection (
            binary_id     INTEGER,
            protection_id INTEGER,
            FOREIGN KEY(binary_id)    REFERENCES Binary(binary_id),
            FOREIGN KEY(protection_id) REFERENCES Protection_bit(protection_id)
        );
    """
}


def create_schema(cursor: Cursor, *, prefix: str = "") -> None:
    """
    Execute every CREATE TABLE statement on the given cursor.

    Parameters
    ----------
    cursor : sqlite3.Cursor
    prefix  : str
        Empty string for the main (in‑memory) DB, or e.g. "disk_db."
        when creating tables inside an attached database.
    """
    for name, ddl in SCHEMA.items():
        cursor.execute(ddl.format(prefix=prefix))
