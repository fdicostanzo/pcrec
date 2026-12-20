#!/usr/bin/env python3
"""spansdes4 (rev 3 proof; r262 coordinator's movers_check.py adapted): each BASE->p3 mover (emit_sweep --movers-out)
compiled by BASE and by the rev 3 U3 text prototype p3 at its stream's engine (--features all); a STANDALONE
`gcc-16 -O1 -c` of EVERY artifact (no driver; r262 F61, lesson 1); answers BASE vs p3 by the lane's drv.c
(alphabet {a,x,\\n,y,0x80}, len<=6, every start)."""
import ast, os, subprocess, sys
R = "/var/tmp/pcrec-claude/scratch/crit-memfn-spans-design3"; P = "/var/tmp/pcrec-claude/scratch/spansdes4"
DRV = R + "/R/subject/evidence3/proto/drv.c"; O = P + "/mv"
BINS = {"base": R + "/base/build/pcrec", "p3": P + "/p3/build/pcrec"}
os.makedirs(O, exist_ok=True)
rows = [l.rstrip("\n").split("\t") for l in open(P + "/sw/default.movers") if l.strip() and not l.startswith("#")]
tot = same = diff = 0; sa = {k: 0 for k in BINS}; skip = 0
for i, r in enumerate(rows):
    stream, key = r[0], r[-1]
    if ":pattern:" not in key: skip += 1; continue
    pat = ast.literal_eval(key.split(":pattern:", 1)[1]).decode("latin-1")
    fl = ["--features", "all"] + (["--engine=vm"] if stream == "c-vm" else [])
    res = {}; sc = {}
    for t, binp in BINS.items():
        d = f"{O}/{t}"; os.makedirs(d, exist_ok=True); c = f"{d}/m{i}.c"
        rr = subprocess.run([binp, "-p", "rx", "-o", c, "--pattern", pat] + fl, capture_output=True)
        if rr.returncode: res[t] = "refused"; sc[t] = "refused"; continue
        rr = subprocess.run(["gcc-16", "-O1", "-c", "-o", "/dev/null", c], capture_output=True)
        sc[t] = "ok" if rr.returncode == 0 else "FAIL"; sa[t] += rr.returncode == 0
        b = f"{d}/m{i}"
        rr = subprocess.run(["gcc-16", "-O1", "-w", f'-DTFILE="{c}"', "-DMAXLEN=6", "-o", b, DRV], capture_output=True)
        if rr.returncode: res[t] = "ccfail"; continue
        rr = subprocess.run(["timeout", "120", b], capture_output=True, text=True)
        res[t] = rr.stdout.strip() or f"rc{rr.returncode}"
    tot += 1; ok = res["base"] == res["p3"] and res["base"].startswith("calls=")
    same += ok; diff += not ok
    print(f"{'SAME' if ok else 'DIFF'}\t{stream}\tstandalone base/p3={sc['base']}/{sc['p3']}\t{pat!r}\t{res['base']}\t{res['p3']}")
print(f"movers={tot} answered_same={same} differ_or_unrun={diff} skipped={skip} standalone_ok base={sa['base']} p3={sa['p3']}")
print(f"VERDICT: {'PASS' if diff == 0 and sa['p3'] == tot else 'CHECK'}")
