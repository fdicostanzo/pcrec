#!/usr/bin/env python3
"""u3plan: lever-on vs default compile census (counts, bytes, stamps).
Population = docs/design/dfa_captures/census.py's (corpus + bench, dedup on bytes).
Arms: DEF = build/pcrec (today's default, the VM-forced twin for movers);
      LEV = build/pcrec-harness --harness=product (what U3 makes default).
Output TSV on stdout. Scratch only."""
import os, re, sys, subprocess, tempfile, importlib.util
from concurrent.futures import ThreadPoolExecutor

W = os.environ["W"]
spec = importlib.util.spec_from_file_location("census", os.path.join(W, "docs/design/dfa_captures/census.py"))
census = importlib.util.module_from_spec(spec); spec.loader.exec_module(census)
census.PCREC = os.path.join(W, "build/pcrec")
census.TESTS = os.path.join(W, "tests")
census.BENCH = os.environ.get("BENCH", "")
OUT = os.environ["OUTDIR"]
KEYS = ["RX_ENGINE", "RX_ENGINE_SEL", "RX_ENGINE_WHY", "RX_DFA_START", "RX_DFA_SCAN", "RX_DFA_STATES",
        "RX_VM_PREFILTER_LANG", "CELLS"]


def arm(pat, fl, enc, lever, idx):
    b = os.path.join(W, "build/pcrec-harness" if lever else "build/pcrec")
    a = [b, "--features", "all", "-p", "rx"]
    if lever:
        a.append("--harness=product")
    if "i" in fl:
        a.append("-i")
    if enc in ("utf8", "utf-8") or "u" in fl:
        a += ["-e", "utf8"]
    o = os.path.join(OUT, "c", "%d_%s.c" % (idx, "L" if lever else "D"))
    a += ["-o", o, "--pattern", pat]
    try:
        r = subprocess.run(a, capture_output=True, timeout=300)
    except subprocess.TimeoutExpired:
        return {"RX_ENGINE": "TIMEOUT"}, 0
    if r.returncode != 0:
        return {"RX_ENGINE": "REFUSED", "RX_ENGINE_WHY": r.stderr.decode("utf8", "replace").strip().split("\n")[0][:120]}, 0
    st = {}
    with open(o, "rb") as fh:
        data = fh.read()
    for l in data.split(b"\n"):
        if l.startswith(b"#define RX_"):
            f = l.decode("utf8", "replace").split(None, 2)
            if len(f) == 3:
                st.setdefault(f[1], f[2].strip().strip('"'))
    n = len(data)
    cells = {}
    for m in re.finditer(rb"rx_([a-z]+)_next_state\[([0-9]+)\]", data):
        cells[m.group(1).decode()] = max(cells.get(m.group(1).decode(), 0), int(m.group(2)))
    st["CELLS"] = ",".join("%s=%d" % kv for kv in sorted(cells.items()))
    os.remove(o)
    h = o[:-2] + ".h"
    if os.path.exists(h):
        os.remove(h)
    return st, n


def one(item):
    idx, ((pat, fl, enc), (src, name)) = item
    d, nd = arm(pat, fl, enc, False, idx)
    l, nl = arm(pat, fl, enc, True, idx)
    esc = pat.decode("latin-1").encode("unicode_escape").decode()
    row = [str(idx), src, name, enc, fl]
    for k in KEYS:
        row.append(d.get(k, "").replace("\t", " "))
    row.append(str(nd))
    for k in KEYS:
        row.append(l.get(k, "").replace("\t", " "))
    row.append(str(nl))
    row.append(census.textscan(pat))
    row.append(esc)
    return "\t".join(row)


def main():
    os.makedirs(os.path.join(OUT, "c"), exist_ok=True)
    pop = list(enumerate(census.population().items()))
    hdr = ["idx", "src", "name", "enc", "flags"] + ["D_" + k for k in KEYS] + ["D_bytes"] + \
          ["L_" + k for k in KEYS] + ["L_bytes", "textscan", "pattern_esc"]
    print("\t".join(hdr))
    with ThreadPoolExecutor(int(os.environ.get("PROCS", "8"))) as ex:
        for r in ex.map(one, pop):
            print(r, flush=True)
    print("# population %d" % len(pop), file=sys.stderr)


if __name__ == "__main__":
    main()
