import os
import lief

# x1 = './trials/files/git/'
x1 = "../files/git"
print(x1)
x2 = os.listdir(x1)
print(x2)
x3 = os.path.join(x1, x2[0])
print(x3)
binary = lief.parse(x3)
# b_list = list(binary.symbols)
# bl = b_list[:10]

# print(bl)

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

binary_sl = symbol_information(x3)
print(binary_sl)