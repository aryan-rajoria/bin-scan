import subprocess
import re
import sys

SYSCALLS = {
    0: "read", 1: "write", 2: "open", 3: "close", 4: "stat", 5: "fstat", 6: "lstat", 7: "poll", 8: "lseek",
    9: "mmap", 10: "mprotect", 11: "munmap", 12: "brk", 13: "rt_sigaction", 14: "rt_sigprocmask",
    15: "rt_sigreturn", 16: "ioctl", 17: "pread64", 18: "pwrite64", 19: "readv", 20: "writev",
    21: "access", 22: "pipe", 23: "select", 24: "sched_yield", 25: "mremap", 26: "msync",
    27: "mincore", 28: "madvise", 29: "shmget", 30: "shmat", 31: "shmctl", 32: "dup", 33: "dup2",
    34: "pause", 35: "nanosleep", 36: "getitimer", 37: "alarm", 38: "setitimer", 39: "getpid",
    40: "sendfile", 41: "socket", 42: "connect", 43: "accept", 44: "sendto", 45: "recvfrom",
    46: "sendmsg", 47: "recvmsg", 48: "shutdown", 49: "bind", 50: "listen", 51: "getsockname",
    52: "getpeername", 53: "socketpair", 54: "setsockopt", 55: "getsockopt", 56: "clone", 57: "fork",
    58: "vfork", 59: "execve", 60: "exit", 61: "wait4", 62: "kill", 63: "uname", 64: "semget",
    65: "semop", 66: "semctl", 67: "shmdt", 68: "msgget", 69: "msgsnd", 70: "msgrcv", 71: "msgctl",
    72: "fcntl", 73: "flock", 74: "fsync", 75: "fdatasync", 76: "truncate", 77: "ftruncate",
    78: "getdents", 79: "getcwd", 80: "chdir", 81: "fchdir", 82: "rename", 83: "mkdir",
    84: "rmdir", 85: "creat", 86: "link", 87: "unlink", 88: "symlink", 89: "readlink",
    90: "chmod", 91: "fchmod", 92: "chown", 93: "fchown", 94: "lchown", 95: "umask",
    96: "gettimeofday", 97: "getrlimit", 98: "getrusage", 99: "sysinfo", 100: "times",
    # ... (rest of the syscall table)
    448: "process_mrelease", 449: "futex_waitv", 450: "set_mempolicy_home_node",
}.items()

REGS_R64 = ["rax", "rbx", "rcx", "rdx", "rsi", "rdi", "rsp", "rbp", "r8", "r9", "r10", "r11", "r12", "r13", "r14", "r15"]
REGS_R32 = ["eax", "ebx", "ecx", "edx", "esi", "edi", "esp", "ebp", "r8d", "r9d", "r10d", "r11d", "r12d", "r13d", "r14d", "r15d"]
REGS_R16 = ["ax", "bx", "cx", "dx", "si", "di", "sp", "bp", "r8w", "r9w", "r10w", "r11w", "r12w", "r13w", "r14w", "r15w"]
REGS_R8 = ["al", "bl", "cl", "dl", "sil", "dil", "spl", "bpl", "r8b", "r9b", "r10b", "r11b", "r12b", "r13b", "r14b", "r15b"]

REG_MAP = {r: r for r in REGS_R64}
REG_MAP.update({r32: r64 for r32, r64 in zip(REGS_R32, REGS_R64)})
REG_MAP.update({r16: r64 for r16, r64 in zip(REGS_R16, REGS_R64)})
REG_MAP.update({r8: r64 for r8, r64 in zip(REGS_R8, REGS_R64)})

REGS_R = "|".join(REGS_R64 + REGS_R32 + REGS_R16 + REGS_R8)


def is_syscall_jump(instruction):
    return bool(re.search(r"\b(call|jmp)\b", instruction) and re.search(r"<(syscall|__syscall_cp)(@GLIBC_[^>]+)?>", instruction))

def analyze_binary(binary_path):
    try:
        objdump_output = subprocess.check_output(["objdump", "-wd", "-j.text", "-M", "intel", binary_path]).decode()
    except subprocess.CalledProcessError as e:
        print(f"Error: objdump failed: {e}")
        return

    current_function = None
    code_for_function = {}
    functions_with_syscall = set()
    functions_with_indirect_syscall = set()

    for line in objdump_output.splitlines():
        match = re.match(r"^[0-9a-f]+ <(.+?)>:", line)
        if match:
            current_function = match.group(1)
            continue

        if current_function is None:
            continue
        if current_function in ("syscall", "__syscall_cp_c"):
            continue

        code = line.strip().split("\t")[2]
        if not code:
            continue
        
        code_for_function.setdefault(current_function, []).append(code.replace(r"[\t ]+", " "))

        if code == "syscall":
            functions_with_syscall.add(current_function)
        if re.search(r"<(syscall|__syscall_cp)(@GLIBC_[^>]+)?>", code):
            functions_with_indirect_syscall.add(current_function)

    # ... (rest of the analysis logic, similar to the Ruby script)
    syscalls_for_function = {}
    not_found_count = 0

    for function_name in functions_with_syscall.union(functions_with_indirect_syscall):
        syscalls_for_function.setdefault(function_name, [])
        if function_name == "_ZN11parking_lot9raw_mutex8RawMutex9lock_slow.+": #Example
            syscalls_for_function[function_name].append(202) #Hardcoded SYS_futex
            continue

        code = code_for_function.get(function_name)

        found = False
        regs = {}
        if code:
            for instruction in code:
                # ... (instruction parsing logic, similar to Ruby script)
                #Use regex to extract the register and value.
                mov_match = re.match(r"mov\s+(%s),(.+)" % REGS_R, instruction)
                if mov_match:
                    reg, value = mov_match.group(1), mov_match.group

