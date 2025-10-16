import argparse
import sqlite3
from pathlib import Path
from typing import Iterable, Set, List
import json
from binscan.extraction_handler.symbols import _corrected_version_info
import math
import multiprocessing as mp

import lief  



# Worker to process one chunk
def worker(chunk: List[str]) -> dict[str, List[str]]:
    return {s: bin_list(args.database, s) for s in chunk}

def extract_global_symbols(binary_path: Path) -> Set[str]:
    """Return a set of demangled global‑binding symbol names in the binary."""
    elf = lief.parse(str(binary_path))
    b_list = list(elf.symbols)
    symbols_list = [_corrected_version_info(i) for i in b_list]
    if '' in symbols_list:
        symbols_list.remove('')
    return symbols_list

def bin_list(database, symbol_name):
    sn = symbol_name
    c = sqlite3.connect(database).cursor()
    c.execute(f"select symbol_id from symbol_names where symbol_name='{symbol_name}'")
    symbol_id = c.fetchall()[0][0]
    c.execute(f"SELECT binary_id from Binary_symbols_link where symbol_id='{symbol_id}'")
    bin_list = c.fetchall()
    bin_list = [ent[0] for ent in bin_list]

    placeholders = ",".join("?" * len(bin_list))
    sql = f"SELECT binary_name FROM   Binary WHERE  binary_id IN ({placeholders})"
    c.execute(sql, bin_list)
    output = c.fetchall()
    binname_list = [o[0] for o in output]
    return binname_list

def main() -> None:
    

    symbols = extract_global_symbols(args.binary)
    multi_value = 16

    chunk_size = len(symbols) // multi_value + 1
    chunks = [symbols[i: min(i + chunk_size, len(symbols))] for i in range(0, len(symbols), chunk_size)]
    
    

    # Run the workers in parallel
    with mp.Pool(processes=multi_value) as pool:
        results = pool.map(worker, chunks)

    # Merge the results
    deps = {}
    for d in results:
        deps.update(d)

    # deps = { symbolname: bin_list(args.database, symbolname) for symbolname in symbols}
    fp = open("nodedeps.json", "w")
    json.dumps(deps, fp,  indent=2, sort_keys=True, ensure_ascii=False)    
    fp.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Discover binary dependencies via shared symbols.")
    parser.add_argument("database", type=Path, help="Path to database.db")
    parser.add_argument("binary",   type=Path, help="Path to ELF binary to analyse")
    args = parser.parse_args()
    main()