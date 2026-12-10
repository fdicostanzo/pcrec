#!/usr/bin/env python3
"""Run the generated .rxt corpus case-by-case against a build via sweep.py's driver.
usage: checkrxt.py MODE [pcrec args]   (MODE default|product; checks the files in sweep.OUT, i.e. `RESTART_OUT=<committed dir>` to check the corpus)
import sys, os, re, glob, tempfile, shutil, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import sweep
mode = sys.argv[1]; extra = sys.argv[2:]
tot = bad = 0
for f in sorted(glob.glob(os.path.join(sweep.OUT, "*.rxt"))):
    blocks = []; cur = None
    for ln, l in enumerate(open(f).read().split("\n"), 1):
        if l.startswith("pattern "): cur = [l[8:], []]; blocks.append(cur)
        elif cur and l.split(" ", 1)[0] in ("ms", "ns", "mc"): cur[1].append((ln, l))
    for pc, cases in blocks:
        d = tempfile.mkdtemp(dir=sweep.SCR)
        err = sweep.build(mode, pc, d, extra)
        if err: print("BUILDFAIL", pc, err); shutil.rmtree(d); continue
        q = []; exp = []
        for ln, l in cases:
            w = l.split(" ")
            if w[0] == "mc":
                s = l[4:l.rindex('"')]; n = int(l.rsplit(" ", 1)[1]); q.append("C 0 %s\n" % s.encode().hex()); exp.append("c %d" % n)
            else:
                P = int(w[1]); s = l[l.index('"')+1:l.rindex('"')] if w[0] == "ns" else l[l.index('"')+1:l.rindex('" ')]
                q.append("S %d %s\n" % (P, s.encode().hex()))
                exp.append("n" if w[0] == "ns" else "m %s %s" % tuple(l.rsplit(" ", 2)[1:]))
        r = subprocess.run([d + "/t"], input="".join(q), capture_output=True, text=True)
        for (ln, l), e, o in zip(cases, exp, r.stdout.splitlines()):
            tot += 1
            if e != o: bad += 1; print("FAIL %s:%d %s expected %s got %s" % (os.path.basename(f), ln, pc, e, o))
        shutil.rmtree(d)
print(mode, "cases", tot, "failed", bad)
