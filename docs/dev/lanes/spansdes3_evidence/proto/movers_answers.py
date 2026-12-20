#!/usr/bin/env python3
"""spansdes3: every U3 prototype mover (emit_sweep --movers-out, byte base) compiled
base vs prototype at its stream's engine (--features all), each run by drv.c over every
subject of {a,x,\\n,y,0x80} up to length 6 at every start; answer hashes compared."""
import ast, os, subprocess, sys
S = "/var/tmp/pcrec-claude/scratch/spansdes3"; D = S + "/ev/drv"; O = S + "/ev/f32/mvans"
os.makedirs(O, exist_ok=True)
rows = [l.rstrip("\n").split("\t") for l in open(S + "/ev/f32/movers_default.txt") if not l.startswith("#")]
same = diff = skip = 0
for i, (stream, cls, key) in enumerate(rows):
    if ":pattern:" not in key: skip += 1; continue
    pat = ast.literal_eval(key.split(":pattern:", 1)[1])
    fl = ["--features", "all"] + (["--engine=vm"] if stream == "c-vm" else [])
    res = []
    for t in ("base", "proto"):
        c = f"{O}/{t}.{i}.c"
        r = subprocess.run([f"{S}/{t}/build/pcrec", "-p", "rx", "-o", c, "--pattern", pat.decode("latin-1")] + fl,
                           capture_output=True)
        if r.returncode: res.append("refused"); continue
        b = f"{O}/{t}.{i}"
        r = subprocess.run(["gcc-16", "-O1", "-w", f'-DTFILE="{c}"', "-DMAXLEN=6", "-o", b, D + "/drv.c"], capture_output=True)
        if r.returncode: res.append("ccfail"); continue
        r = subprocess.run(["timeout", "120", b], capture_output=True, text=True)
        res.append(r.stdout.strip() or f"rc{r.returncode}")
    ok = res[0] == res[1] and res[0].startswith("calls=")
    same += ok; diff += not ok
    print(f"{'SAME' if ok else 'DIFF'}\t{stream}\t{key}\t{res[0]}\t{res[1]}")
print(f"movers={len(rows)} answered_same={same} differ_or_unrun={diff} skipped={skip}")
print(f"VERDICT: {'PASS' if diff == 0 else 'CHECK'}")
