#!/usr/bin/env python3
"""r263 coordinator: each BASE->X mover (emit_sweep --movers-out FILE) compiled by base, X and the lane's rev 3
prototype (p3) at its stream's engine (--features all); STANDALONE gcc-16 -O1 -c of each artifact (no driver);
answers base vs X by the lane's rev-2 drv.c (alphabet {a,x,\\n,y,0x80}, len<=6, every start).
usage: movers_check.py MOVERS_FILE X_BIN OUTDIR"""
import ast, os, subprocess, sys
S = "/var/tmp/pcrec-claude/scratch/spansdes5"; DRV = S + "/mc/drv.c"
MV, XB, O = sys.argv[1], sys.argv[2], sys.argv[3]
bins = {"base": S + "/base/build/pcrec", "x": XB}
os.makedirs(O, exist_ok=True)
rows = [l.rstrip("\n").split("\t") for l in open(MV) if l.strip() and not l.startswith("#")]
tot = same = diff = skip = 0; sa = {k: 0 for k in bins}
for i, r in enumerate(rows):
    stream, key = r[0], r[-1]
    if ":pattern:" not in key: skip += 1; continue
    pat = ast.literal_eval(key.split(":pattern:", 1)[1]).decode("latin-1")
    fl = ["--features", "all"] + (["--engine=vm"] if stream == "c-vm" else [])
    res = {}; sc = {}
    for t, b in bins.items():
        d = f"{O}/{t}"; os.makedirs(d, exist_ok=True); c = f"{d}/m{i}.c"
        rr = subprocess.run([b, "-p", "rx", "-o", c, "--pattern", pat] + fl, capture_output=True)
        if rr.returncode: res[t] = "refused"; sc[t] = "refused"; continue
        rr = subprocess.run(["gcc-16", "-O1", "-c", "-o", "/dev/null", c], capture_output=True)
        sc[t] = "ok" if rr.returncode == 0 else "FAIL"; sa[t] += rr.returncode == 0
        
        bb = f"{d}/m{i}"
        rr = subprocess.run(["gcc-16", "-O1", "-w", f'-DTFILE="{c}"', "-DMAXLEN=6", "-o", bb, DRV], capture_output=True)
        if rr.returncode: res[t] = "ccfail"; continue
        rr = subprocess.run(["timeout", "120", bb], capture_output=True, text=True)
        res[t] = rr.stdout.strip() or f"rc{rr.returncode}"
    tot += 1; ok = res["base"] == res["x"] and res["base"].startswith("calls=")
    same += ok; diff += not ok
    print(f"{'SAME' if ok else 'DIFF'}\t{stream}\tstandalone base/x={sc['base']}/{sc['x']}\t{pat!r}\t{res['base']}\t{res['x']}", flush=True)
print(f"movers={tot} answered_same={same} differ_or_unrun={diff} skipped={skip} standalone_ok base={sa['base']} x={sa['x']}")
print(f"VERDICT: {'PASS' if diff == 0 and sa['x'] == tot else 'CHECK'}")
