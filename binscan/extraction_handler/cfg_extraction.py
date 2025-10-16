import angr
import hashlib
import ssdeep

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
    return instructions

def return_function_dict(binary_path):
    return_dict = {}
    proj = angr.Project(binary_path, auto_load_libs=False)
    cfg = proj.analyses.CFGFast()
    for func in cfg.kb.functions.values():
        name = func.name
        addr = func.addr
        instructions = extract_function_data(func)
        return_dict[name] = instructions
    
    return return_dict

def get_sha256_fuzzy_from_instruction(instructions):
    instr_str = " ".join(instructions)
    sha256 = hashlib.sha256(instr_str.encode()).hexdigest()
    fuzzy = ssdeep.hash(instr_str)
    return sha256, fuzzy

    
    
