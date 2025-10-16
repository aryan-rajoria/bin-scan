#!/usr/bin/env python3
"""
deps_from_symbols.py  –  Discover binary‑level dependencies via shared symbol IDs.

Schema assumptions
------------------
Symbol_names(symbol_id INTEGER PRIMARY KEY, symbol_name TEXT NOT NULL)
Binary_symbols_link(binary_id INTEGER, symbol_id INTEGER)
Binary(binary_id INTEGER PRIMARY KEY, binary_name TEXT NOT NULL)

The script:
1.  Uses LIEF to read *global* symbols from the target binary.
2.  Looks up each symbol in Symbol_names to obtain its symbol_id.
3.  Finds every other binary_id linked to those symbol_id values.
4.  Resolves the binary_id ➜ binary_name in the Binary table.
"""

import argparse
import sqlite3
from pathlib import Path
from typing import Iterable, Set, List

import lief               # pip install lief


# ------------------------------------------------------------
# Low‑level helpers
# ------------------------------------------------------------

def extract_global_symbols(binary_path: Path) -> Set[str]:
    """Return a set of demangled global‑binding symbol names in the binary."""
    elf = lief.parse(str(binary_path))
    names: Set[str] = set()
    for sym in elf.symbols:
        # Only keep externally visible symbols (GLOBAL / WEAK, etc.)
        if sym.binding != lief.ELF.Symbol.BINDING.GLOBAL:
            continue
        name = sym.demangled_name or sym.name
        if name:
            names.add(name)
    return names


def symbol_ids_from_names(cur: sqlite3.Cursor, symbols: Iterable[str]) -> Set[int]:
    """Translate symbol names ➜ symbol_id set (exact match)."""
    q = "SELECT symbol_id FROM Symbol_names WHERE symbol_name = ?"
    found: Set[int] = set()
    for name in symbols:
        cur.execute(q, (name,))
        row = cur.fetchone()
        if row:
            found.add(row[0])
    return found


def binaries_from_symbol_ids(cur: sqlite3.Cursor, sym_ids: Iterable[int]) -> Set[int]:
    """Return every binary_id that references *any* of the given symbol_id values."""
    if not sym_ids:
        return set()
    results = set()

    q = f"SELECT binary_id FROM Binary_symbols_link WHERE symbol_id = ?;"
    for sym in sym_ids:
        cur.execute(q, (sym, ))
        result = cur.fetchall()
        result = [ r[0] for r in result ]
        results.update(result)
    return results


def binary_names_from_ids(cur: sqlite3.Cursor, bin_ids: Iterable[int]) -> List[str]:
    """Map binary_id ➜ binary_name, preserving alphabetical order."""
    if not bin_ids:
        return []
    placeholders = ",".join("?" for _ in bin_ids)
    q = f"""
        SELECT binary_name
        FROM Binary
        WHERE binary_id IN ({placeholders})
        ORDER BY binary_name
    """
    cur.execute(q, tuple(bin_ids))
    return [r[0] for r in cur.fetchall()]


# ------------------------------------------------------------
# Top‑level workflow
# ------------------------------------------------------------

def find_dependencies(db_path: Path, binary_path: Path) -> List[str]:
    """Return a list of binaries that share at least one symbol with *binary_path*."""
    # 1.  Read symbols from the binary
    symbols = extract_global_symbols(binary_path)

    with sqlite3.connect(str(db_path)) as conn:
        cur = conn.cursor()

        # Optional: find this binary’s own binary_id so we can exclude it later
        # cur.execute("SELECT binary_id FROM Binary WHERE binary_name = ?", (str(binary_path),))
        # row = cur.fetchone()
        this_binary_id = None

        # 2.  symbol_name ➜ symbol_id
        sym_ids = symbol_ids_from_names(cur, symbols)

        # 3.  symbol_id ➜ binary_id
        bin_ids = binaries_from_symbol_ids(cur, sym_ids)

        # 4.  Remove self
        if this_binary_id is not None and this_binary_id in bin_ids:
            bin_ids.remove(this_binary_id)

        # 5.  binary_id ➜ binary_name
        return binary_names_from_ids(cur, bin_ids)


# ------------------------------------------------------------
# CLI entry‑point
# ------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Discover binary dependencies via shared symbols.")
    parser.add_argument("database", type=Path, help="Path to database.db")
    parser.add_argument("binary",   type=Path, help="Path to ELF binary to analyse")
    args = parser.parse_args()

    deps = find_dependencies(args.database, args.binary)
    if deps:
        print("Dependencies inferred from shared symbols:")
        for d in deps:
            print("  •", d)
    else:
        print("No dependencies found (no shared symbols in the DB).")


if __name__ == "__main__":
    main()
