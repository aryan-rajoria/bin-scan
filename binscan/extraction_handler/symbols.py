import lief

def _corrected_version_info(bso):
    if bso.has_version and bso.symbol_version.has_auxiliary_version:
        return f"{bso.demangled_name}@{bso.symbol_version.symbol_version_auxiliary.name}"
    else:
        return f"{bso.demangled_name}"

def symbol_information(binary_path):
    binary = lief.parse(binary_path)
    b_list = list(binary.symbols)
    symbols_list = [_corrected_version_info(i) for i in b_list]
    if '' in symbols_list:
        symbols_list.remove('')
    return symbols_list
