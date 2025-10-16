import sys
import sqlite3
import angr
import hashlib
import ssdeep
import json

def extract_function_data(func):
    instructions = []
    calls = []

    for block in func.blocks:
        for insn in block.capstone.insns:
            mnemonic = insn.mnemonic
            instructions.append(mnemonic)
            if mnemonic == "call":
                try:
                    call_addr = insn.operands[0].imm
                    calls.append(hex(call_addr))
                except:
                    calls.append("indirect")

    instr_str = " ".join(instructions)
    sha256 = hashlib.sha256(instr_str.encode()).hexdigest()
    fuzzy = ssdeep.hash(instr_str)

    return {
        "instructions": instructions,
        "sha256": sha256,
        "fuzzy": fuzzy,
        "calls": calls
    }

if len(sys.argv) != 3:
    print(f"Usage: {sys.argv[0]} <binary> <output_db>")
    sys.exit(1)

binary_path = sys.argv[1]
db_path = sys.argv[2]

# Initialize angr
proj = angr.Project(binary_path, auto_load_libs=False)
cfg = proj.analyses.CFGFast()

# SQLite setup
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS functions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    address INTEGER,
    data TEXT
)
""")

for func in cfg.kb.functions.values():
    name = func.name
    addr = func.addr
    if str(func.name).startswith("sub_"):
        continue

    func_data = extract_function_data(func)
    func_data_json = json.dumps(func_data)

    cur.execute("INSERT INTO functions(name, address, data) VALUES (?, ?, ?)",
                (name, addr, func_data_json))

conn.commit()
conn.close()

print(f"Extracted semantic data for {len(cfg.kb.functions)} functions into {db_path}")
