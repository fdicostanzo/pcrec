"""lane capu4c: --emit-facts of two builds over every distinct corpus pattern: every changed line must be `group_offsets`,
its `used` column going no -> yes. facts_moves.py REF NEW TESTS_DIR"""
import collections, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(sys.argv[3], "captures"))
import fixed_check
class T: pcrec = sys.argv[2]; t_cc = 60
pop = {(r[0], r[1]) for r in fixed_check.corpus(T)}
def one(op):
    o, p = op
    a = ["--features", "all", "--emit-facts"] + (["-i"] if "i" in o else []) + (["--ucp"] if "p" in o else []) + ["--pattern", p]
    x, y = (subprocess.run([b] + a, capture_output=True) for b in sys.argv[1:3])
    if x.returncode != y.returncode or x.stderr != y.stderr: return "asymmetric"
    if x.returncode: return "refused"
    if x.stdout == y.stdout: return "same"
    la, lb = x.stdout.split(b"\n"), y.stdout.split(b"\n")
    if len(la) != len(lb): return "OTHER"
    for i, j in zip(la, lb):
        if i != j:
            f = i.split(b"\t")
            if f[1] != b"group_offsets" or f[5] != b"no": return "OTHER"
            f[5] = b"yes"
            if b"\t".join(f) != j: return "OTHER"
    return "used no>yes"
with ThreadPoolExecutor(4) as ex: print(len(pop), dict(collections.Counter(ex.map(one, pop))))
