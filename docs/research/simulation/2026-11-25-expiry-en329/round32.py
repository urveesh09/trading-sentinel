"""Immutable ancestry and explicit paths. Imports do not start a replay or provider."""
from pathlib import Path
import ctypes
import json
import sys

HERE = Path(__file__).resolve().parent
P31 = HERE.parent / '2026-11-25-expiry-en324'
PROPOSAL = HERE.parent / '2026-11-25-expiry-en329-plan'
sys.dont_write_bytecode = True
sys.path.insert(0, str(P31))
import run31 as Q31
Q30 = Q31.Q
V = Q30.V
L4, R, I, D, M, G, P = V.L4, V.R, V.I, V.D, V.M, V.V.G, V.V.P23
read, atomic, sha, clean, git = Q30.read, Q30.atomic, Q30.sha, Q30.clean, Q30.git
sys.path.insert(0, str(HERE))


def available_mib():
    class Status(ctypes.Structure):
        _fields_ = [('length',ctypes.c_ulong),('load',ctypes.c_ulong)] + [(n,ctypes.c_ulonglong) for n in
                    ('total','available','page_total','page_available','virt_total','virt_available','ext')]
    z = Status(); z.length = ctypes.sizeof(z)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(z))
    return z.available // 2**20


def memory_guard(minimum=900):
    free = available_mib()
    if free < minimum:
        raise MemoryError(f'Host memory guard:{free}MiB available;need{minimum};no heavy replay started')


def bind_templates():
    """Restore already frozen rule metadata without loading the large old cohort."""
    early = read(HERE.parent / '2026-11-24-expiry-en226/templates22.json')
    late = read(HERE.parent / '2026-11-24-expiry-en241/late23.json')
    for src, dst in ((early,G.TEMPLATE),(late,P.LATE)):
        for u,z in src.items():
            dst[u] = dict(z,rule=Q31.E.X.E.restored_rule(z['rule']))


bind_templates()
