#!/usr/bin/env python3
"""wclass_timing.py -- how fast is a wide class (\\p{L}) in each form pcrec has? (D227; written before any timing.)

  wclass_timing.py --check PCREC FORCED WORK   build every cell, compare the ANSWERS of the three arms; times nothing
  wclass_timing.py --run PCREC FORCED WORK     the same, then the timing; writes timing_raw_<UTC>.tsv here

ARMS, one pattern, utf8, --features all: `today` = PCREC (main 5d64bafaa); `vm` = PCREC --engine=vm; `step` = FORCED, the same
commit with force_charstep.patch. A cell is a (pattern, text); a run finds all matches; its reading is the median over 9 rounds
of arm/today, the arms interleaved with a rotating start, each run at least 15 ms. `today2` is today's executable again: the null.
The run is good when 95% of the nulls lie in 0.95..1.05. An answer that differs in any arm voids the cell and is printed.
An arm whose matcher returns an error (a step limit) GAVE UP: printed, counted, and left out of that cell; a cell where `today`
gave up is not timed. Builds and answers use 3 workers; the timing is one process.
READ, not judged: D227 already chose the form. Printed: per pattern and per text the median of step/today and vm/today, every
cell where step is over 4 times slower than today (those go to the owner), and the compile time and C size of each arm.
The texts are not committed (D215 addendum 3) and never quoted: a text is named by its language."""
import hashlib, os, statistics as st, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, HERE + "/../keepbyte_evidence")
from keep_timing import DRV
CV = "/var/tmp/pcrec-pcrec/scratch/langtext/cv/"; LANGS = "en de vi ru el ar hi ja zh-CN".split(); ARMS = ("today", "vm", "step")
PATS = [r"\p{L}+", r"\p{Lu}\p{L}*", r"\p{L}{2,30}@", r"\p{L}{3,8}", r"(?:\p{L}+[ ,.]*){3,8}\?", r"\p{L}+ing", r"[\p{L}\p{N}]+-[\p{L}\p{N}]+", r"\p{L}+[.?!]", r"x\p{L}+y"]
OUT = 4.0; SIZE = 1 << 19


def texts(work):
    d = work + "/t"; os.makedirs(d, exist_ok=True); F = {}
    for l in LANGS:
        b = open(CV + l + "__sentence-collector.txt", "rb").read(); b = (b * (SIZE // len(b) + 1))[:SIZE].decode("utf8", "ignore").encode()
        F[l] = d + "/" + l; open(F[l], "wb").write(b)
    b = b"".join(b"".join(open(F[l], "rb").read().splitlines(True)[i:i + 3]) for i in range(0, 900, 3) for l in LANGS)[:SIZE]
    F["mixed"] = d + "/mixed"; open(F["mixed"], "wb").write(b.decode("utf8", "ignore").encode())
    return F


def build(pc, extra, pat, work):
    t = time.perf_counter(); d = work + "/b/" + hashlib.sha256(repr((pc, extra, pat)).encode()).hexdigest()[:16]; os.makedirs(d, exist_ok=True)
    r = subprocess.run([pc, "-p", "rx", "-e", "utf8", "--features", "all", *extra, "-o", d + "/rx.c", "--pattern", pat], capture_output=True, timeout=60)
    t = time.perf_counter() - t
    if r.returncode: sys.exit("VOID: %s refused %s: %s" % (pc, pat, r.stderr.decode()[:200]))
    open(d + "/m.c", "w").write(DRV); subprocess.run(["gcc", "-O2", "-w", "-I" + d, d + "/m.c", "-o", d + "/x"], check=True)
    return d + "/x", t, os.path.getsize(d + "/rx.c")


def run(x, f, reps):
    r = subprocess.run([x, f, str(reps)], capture_output=True, text=True, timeout=120)
    if r.returncode == 3: return None, None     # the driver's code for a negative rx_search
    r.check_returncode(); ms, ans = r.stdout.split(); return float(ms), ans


def main():
    mode, pc, forced, work = sys.argv[1:]; os.makedirs(work, exist_ok=True); F = texts(work); X = {}; rows = []; bad = gave = 0; pool = ThreadPoolExecutor(3)
    for p in PATS:
        for a, (c, e) in zip(ARMS, ((pc, []), (pc, ["--engine=vm"]), (forced, []))): X[p, a] = pool.submit(build, c, e, p, work)
    X = {k: v.result() for k, v in X.items()}
    for p in PATS:
        if b'DFA_SCAN "char-step"' not in open(os.path.dirname(X[p, "step"][0]) + "/rx.c", "rb").read(): sys.exit("VOID: no char-step in " + p)
        print("build  %-28s" % p + "".join("  %s %.3f s %d B" % (a, *X[p, a][1:]) for a in ARMS), flush=True)
    cells = []; A = {(p, l, a): pool.submit(run, X[p, a][0], F[l], 0) for p in PATS for l in F for a in ARMS}
    for p in PATS:
        for l in F:
            r = {a: A[p, l, a].result()[1] for a in ARMS}; up = [a for a in ARMS if r[a] is None]; gave += len(up)
            if up: print("GAVE UP  %s on %s: %s" % (p, l, ", ".join(up)))
            if len({v for v in r.values() if v}) > 1: bad += 1; print("ANSWERS DIFFER", p, l, r)
            elif "today" not in up: cells.append((p, l, up))
    print("answers: %d cells to time, %d differ, %d give-ups" % (len(cells), bad, gave), flush=True)
    if mode != "--run": return
    print("load", open("/proc/loadavg").read().split()[0]); names = ("today", "vm", "step", "today2"); R = {}
    for p, l, up in cells:
        on = [a for a in names if a not in up]; x = {a: X[p, a.rstrip("2")][0] for a in on}; n = {}; t = {a: [] for a in on}
        for a in on: n[a] = max(1, min(400, int(15 / max(run(x[a], F[l], 1)[0], 0.01)) + 1))
        for i in range(9):
            for k in range(len(on)): a = on[(i + k) % len(on)]; t[a].append(run(x[a], F[l], n[a])[0])
        R[p, l] = {a: st.median(u / v for u, v in zip(t[a], t["today"])) if a in on else float("nan") for a in names[1:]}; rows.append((p, l, st.median(t["today"]), *(R[p, l][a] for a in names[1:])))
    out = HERE + "/timing_raw_" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + ".tsv"
    open(out, "w").write("pattern\ttext\ttoday_ms\tvm/today\tstep/today\tnull\n" + "".join("%s\t%s\t%.4f\t%.3f\t%.3f\t%.3f\n" % r for r in rows))
    for what, k, keys in (("pattern", 0, PATS), ("text", 1, list(F))):
        for q in keys:
            s = [r for r in rows if r[k] == q]
            if s: print("%-8s%-28s step/today %.2f (%.2f to %.2f)   vm/today %.2f" % (what, q, st.median(r[4] for r in s), min(r[4] for r in s), max(r[4] for r in s), st.median([r[3] for r in s if r[3] == r[3]] or [float("nan")])))
    for r in rows:
        if r[4] > OUT: print("OVER %.0fx: %s on %s step/today %.2f" % (OUT, r[0], r[1], r[4]))
    good = sum(0.95 <= r[5] <= 1.05 for r in rows); ok = good >= 0.95 * len(rows)
    print("load", open("/proc/loadavg").read().split()[0]); print("VERDICT: %s; nulls in band %d of %d; answers differing %d; gave up %d; over %.0fx %d; %s" % ("good run" if ok and not bad else "NO READING", good, len(rows), bad, gave, OUT, sum(r[4] > OUT for r in rows), out))


main()
