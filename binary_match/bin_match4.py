import argparse
import sqlite3
from pathlib import Path
from typing import Iterable, Set, List
import json
from binscan.extraction_handler.symbols import _corrected_version_info
import math
import multiprocessing as mp
import time
from collections import defaultdict

import lief  

# # Worker to process one chunk
# def worker(chunk: List[str]) -> dict[str, List[str]]:
#     return {s: bin_list(args.database, s) for s in chunk}

def extract_global_symbols(binary_path: Path) -> Set[str]:
    """Return a set of demangled global‑binding symbol names in the binary."""
    elf = lief.parse(str(binary_path))
    b_list = list(elf.symbols)
    symbols_list = [_corrected_version_info(i) for i in b_list]
    if '' in symbols_list:
        symbols_list.remove('')
    return symbols_list


def bin_list_batched(database, symbol_names):
    try:
        c = sqlite3.connect(database).cursor()

        start_time = time.perf_counter()
        placeholders = ','.join("?" * len(symbol_names))
        get_symbol_id = f"select symbol_id, symbol_name from symbol_names where symbol_name IN ({placeholders})"
        c.execute(get_symbol_id, symbol_names)
        output = c.fetchall()
        symbol_ids = [o[0] for o in output]
        symbol_names_dict = {o[0]: o[1] for o in output}
        end_time = time.perf_counter()

        print(f"time taken for symbol_id: {end_time - start_time} secs")

        start_time = time.perf_counter()
        placeholders = ','.join("?" * len(symbol_ids))
        get_project_name = f"SELECT symbol_id, binary_id from Binary_symbols_link where symbol_id IN ({placeholders})"
        c.execute(get_project_name, symbol_ids)
        output = c.fetchall()
        bin_list = [ent[1] for ent in output]
        sym_bin_dict = defaultdict(list)
        _ = [sym_bin_dict[sym_id].append(bin_id) for sym_id, bin_id in output]
        end_time = time.perf_counter()
        print(f"time taken for bin_list: {end_time - start_time} secs and Length = {len(bin_list)}")

        bin_name_dict = {}
        start_time = time.perf_counter()
        if len(bin_list)<1000:
            placeholders = ",".join("?" * len(bin_list))
            sql = f"SELECT binary_id, project_id FROM  Binary WHERE  binary_id IN ({placeholders})"
            c.execute(sql, bin_list)
            output = c.fetchall()
            bin_name_dict = {bin_id: project_id for bin_id, project_id in output}
            project_id_list = list(set([project_id for bin_id, project_id in output]))
        else:
            chunk_size = 999
            chunks = [bin_list[i:i + chunk_size] for i in range(0, len(bin_list), chunk_size)]
            chunks.append( bin_list[(len(bin_list)//chunk_size)*chunk_size: len(bin_list)] )
            project_id_list = set()
            for limited_bins in chunks:
                placeholders = ",".join("?" * len(limited_bins))
                sql = f"SELECT binary_id, project_id FROM  Binary WHERE  binary_id IN ({placeholders})"
                c.execute(sql, limited_bins)
                output = c.fetchall()
                bin_name_dict_mini = {bin_id: project_id for bin_id, project_id in output}
                project_id_list_mini = set([project_id for bin_id, project_id in output])
                project_id_list.update(project_id_list_mini)
                bin_name_dict.update(bin_name_dict_mini)
            
            project_id_list = list(project_id_list)
        
        end_time = time.perf_counter()
        print(f"time taken for binname_list: {end_time - start_time} secs")

        start_time = time.perf_counter()
        placeholders = ','.join("?" * len(project_id_list))
        get_project_name = f"SELECT project_name, project_id from Project where project_id IN ({placeholders})"
        c.execute(get_project_name, project_id_list)
        output = c.fetchall()
        project_map = {o[1]: o[0] for o in output}
        end_time = time.perf_counter()
        print(f"time taken for project names dict: {end_time - start_time} secs")

        start_time = time.perf_counter()
        sym_bin_name_dict = {symbol_names_dict[sym_id]: list(set([project_map[bin_name_dict[bin_id]] for bin_id in sym_bin_dict[sym_id]])) for sym_id in sym_bin_dict.keys()}
        end_time = time.perf_counter()
        print(f"time taken for symbol names dict: {end_time - start_time} secs")
    except sqlite3.OperationalError as e:
        print(e)
        print(bin_list[:min(10, len(bin_list))])
        print(len(bin_list))
    return sym_bin_name_dict

from concurrent.futures import ProcessPoolExecutor, as_completed

# ---- main -------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Discover binary dependencies via shared symbols.")
    parser.add_argument("database", type=Path, help="Path to database.db")
    parser.add_argument("binary",   type=Path, help="Path to ELF binary to analyse")
    args = parser.parse_args()

    start_time = time.perf_counter()
    symbols = list(extract_global_symbols(args.binary))
    # symbols = symbols[:10000]
    end_time = time.perf_counter()
    print(symbols[:10], len(symbols))

    print(f"time taken: {end_time - start_time} secs")
    chunk_size = 1000
    chunks = [symbols[i:i + chunk_size] for i in range(0, len(symbols), chunk_size)]
    # adding the last remaining symbols
    chunks.append( symbols[(len(symbols)//chunk_size)*chunk_size : len(symbols)] )

    deps: dict[str, list[str]] = {}
    
    with ProcessPoolExecutor(max_workers=8) as executor:
        # futures = [executor.submit(_worker_chunk, str(args.database), c) for c in chunks]
        futures = [executor.submit(bin_list_batched, str(args.database), c) for c in chunks]
        for fut in as_completed(futures):
            deps.update(fut.result())

    with open("nodedeps2.json", "w", encoding="utf-8") as fp:
        json.dump(deps, fp, indent=2, sort_keys=True, ensure_ascii=False)




if __name__ == "__main__":
    main()