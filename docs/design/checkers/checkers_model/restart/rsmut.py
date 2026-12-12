"""rsmut.py -- the verdict's own failing direction (restart_theory.md rev 2, r202 RS-12/RS-16).

    RSBIN=.. RSWORK=<scratch> python3 -I rsmut.py POOL N JOBS OUTDIR

Copies rscheck.py/rsrun.py/rssum.py into OUTDIR/<name>/, applies ONE textual mutant per copy, runs the slice (the G2
and G3 families of POOL) and the plant controls, and reads rssum.py's exit status.  The base copy must be GREEN and
every mutant RED; A1 must also be caught on at least two distinct patterns (RS-16: the move rule's threshold is
reproduced by more than one hand-planted row).  The three mutants r202's check lens left green:
  C3  the composed driver scores every run right            -> caught by "ungated composed wrong 0"
  T7  the theorem verdict := the actual outcome             -> caught by the gate-off plant run's THM-MISS 0
  G1  the faithfulness gate switched off                    -> caught by the gate plant run's rejects 0
and A1 (ADMIT's move row drops `L - q >= W`)                -> admit-UNSOUND, on >= 2 patterns.
Prints one line per copy and `== rsmut VERDICT GREEN|RED`; exits 0 iff GREEN."""
import json, os, shutil, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
pool, N, jobs, outdir = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(outdir, exist_ok=True)
slice_f = os.path.join(outdir, "slice.txt")
with open(slice_f, "w") as w:
    for l in open(pool):
        if l.split("\t", 1)[0] in ("G2", "G3"): w.write(l)

MUTANTS = {
    "base": [],
    "C3": [("composed[(rowname, gated, e == end_of(U[f]))] += 1", "composed[(rowname, gated, True)] += 1")],
    "T7": [('"thm-ok" if th == act else "THM-MISS"', '"thm-ok" if True else "THM-MISS"')],
    "G1": [("if bad and gate:", "if False:")],
    "A1": [('adm = P["en"] or (dom and L - q >= M.W)', 'adm = P["en"] or dom')],
}
# which runs each copy needs (the others cannot move its verdict)
RUNS = {"base": ("main", "gate", "thm"), "C3": ("main",), "T7": ("thm",), "G1": ("gate",), "A1": ("main",)}
PLANT = "P3"


def run_copy(name):
    cd = os.path.join(outdir, name); os.makedirs(cd, exist_ok=True)
    for f in ("rscheck.py", "rsrun.py", "rssum.py"): shutil.copy(os.path.join(D, f), cd)
    src = open(os.path.join(cd, "rscheck.py")).read()
    for a, b in MUTANTS[name]:
        if src.count(a) != 1: raise SystemExit("mutant %s: anchor %r found %d times" % (name, a, src.count(a)))
        src = src.replace(a, b)
    open(os.path.join(cd, "rscheck.py"), "w").write(src)
    outs = {}
    for r in RUNS[name]:
        env = dict(os.environ)
        if r != "main": env["RSPLANT"] = PLANT
        if r == "thm": env["RSGATE"] = "off"
        o = os.path.join(cd, r + ".out"); outs[r] = o
        subprocess.run([sys.executable, "-I", os.path.join(cd, "rsrun.py"), slice_f, N, jobs, o], env=env, check=True)
    # a copy that skipped a run reads the BASE copy's file for it (the mutant cannot move it)
    base = os.path.join(outdir, "base")
    get = lambda r: outs.get(r, os.path.join(base, r + ".out"))
    p = subprocess.run([sys.executable, "-I", os.path.join(cd, "rssum.py"), get("main"), "--plants", get("gate"), get("thm")],
                       capture_output=True, text=True)
    open(os.path.join(cd, "sum.txt"), "w").write(p.stdout)
    reds = [l for l in p.stdout.splitlines() if l.startswith("RED:")]
    pats = set()
    if name == "A1":
        for l in open(get("main")):
            r = json.loads(l)
            if r.get("status") == "ok" and any(k.endswith("admit-UNSOUND") and v for k, v in r["counts"].items()):
                pats.add(r["pattern"])
    return p.returncode, reds, sorted(pats)


fail = []
for name in ("base", "C3", "T7", "G1", "A1"):
    rc, reds, pats = run_copy(name)
    want_red = name != "base"
    ok = (rc != 0) == want_red
    if name == "A1" and len(pats) < 2: ok = False
    print("%-5s rc=%d %s %s%s" % (name, rc, "as-expected" if ok else "UNEXPECTED", "; ".join(reds)[:300],
                                  (" | A1 patterns: %d %s" % (len(pats), pats[:6])) if name == "A1" else ""), flush=True)
    if not ok: fail.append(name)
print("== rsmut VERDICT", "RED " + ",".join(fail) if fail else "GREEN")
sys.exit(1 if fail else 0)
