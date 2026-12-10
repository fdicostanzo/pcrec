#!/usr/bin/env python3
"""u3rev9: the lever arm's emitted TABLE CELLS over rev9.py's population, every
transition table counted (the `*_next_state` DFA tables AND the product's
`prime_*_next` priming tables; F1's unit, the one PCREC_MAX_TABLE_ENTRIES counts
per site), plus the bytes breakdown (DFA state tables / product tables / other
data / code) of composed.py. No perf (bytes and cells are deterministic).
Writes L/art.c per job under OUTDIR (scratch)."""
import importlib.util, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
EV = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("N1M", "-")


def load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(EV, name + ".py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


rev9 = load("rev9")
W = os.environ["W"]; OUT = os.environ["OUTDIR"]
SRC = open(os.path.join(EV, "composed.py")).read()
BD = SRC[SRC.index("STATE = re.compile"):SRC.index("def arm(")]
exec(BD)  # STATE, PROD, breakdown(): one copy of the classifier


def job(item):
    tag, pat, fl, src = item
    d = os.path.join(OUT, "j", re.sub(r"[^A-Za-z0-9_.-]", "_", tag), "L"); os.makedirs(d, exist_ok=True)
    o = os.path.join(d, "art.c")
    a = rev9.args(W + "/build/pcrec-harness", fl, True)
    r = subprocess.run([b"nice", b"-n", b"19"] + [x.encode() for x in a] + [b"-o", o.encode(), b"--pattern", pat],
                       capture_output=True, timeout=900)
    if r.returncode or not os.path.exists(o):
        shutil.rmtree(os.path.dirname(d), ignore_errors=True)
        return "\t".join([tag, "REFUSED"] + ["0"] * 7)
    data = open(o, "rb").read()
    cells = [int(m.group(2)) for m in re.finditer(rb"rx_([a-z_]*next_state|prime_[a-z]+_next)\[([0-9]+)\]", data)]
    eng = re.search(rb'#define RX_ENGINE "([a-z]+)"', data)
    b = breakdown(o)
    shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    return "\t".join(map(str, [tag, eng.group(1).decode() if eng else "?", sum(cells), max(cells) if cells else 0] + list(b)))


items = []
import csv
for r in csv.DictReader(open(os.path.join(EV, "movers_4a887001c.tsv")), delimiter="\t"):
    if not r["idx"].isdigit(): continue
    pat = r["pattern_esc"].encode().decode("unicode_escape").encode("latin-1")
    fl = []
    if r["enc"] in ("utf8", "utf-8") or "u" in r["flags"]: fl.append("utf8")
    if "i" in r["flags"]: fl.append("i")
    items.append(("m" + r["idx"], pat, " ".join(fl), r["src"]))
for tag, pat, fl in rev9.WITNESS:
    items.append((tag, pat.encode("utf8"), fl, "witness"))
print("tag\tL_eng\tcells_all_sum\tcells_all_max\tbytes\tstate_tables\tproduct_tables\tother_data\tcode")
with ThreadPoolExecutor(int(os.environ.get("PROCS", "8"))) as ex:
    for l in ex.map(job, items): print(l, flush=True)
