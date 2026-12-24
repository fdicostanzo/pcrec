#!/usr/bin/env python3
"""drill.py OLD NEW OUT.tsv [--enc byte|utf8] [--jobs J] [--prefix '(*UCP)'] [--only-anchor] -- the scan-choice table over every corpus and
realistic pattern: OLD is T's compiler, NEW the trial (feature_patch.py; its CARET_* environment passes through). OUT gets one line per
pattern whose NFA holds a start anchor, or whose C moved, or whose verdict moved: rows taken by the attempts of the outermost compile,
stamps before and after, `same` or `moved` C, the refusal. Counts on stdout. In corpus order, so two runs print the same."""
import collections, os, re, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "reread_evidence"))
import census
av = sys.argv[1:]; opt = lambda k, d: av[av.index(k) + 1] if k in av else d
OLD, NEW, OUT = av[:3]; ENC = opt("--enc", "byte"); PRE = opt("--prefix", "")
TMP = tempfile.mkdtemp(prefix="caret2."); loc = threading.local(); env = dict(os.environ, CARET_TRACE="1")
def emit(cc, p):
    if not hasattr(loc, "d"): loc.d = tempfile.mkdtemp(dir=TMP)
    f = loc.d + "/rx.c"
    r = subprocess.run(["timeout", "30", cc, "-p", "rx", "--features", "all", "-fno-comments", "-e", ENC, "-o", f, "--pattern", (PRE + p).encode("latin1")], capture_output=True, env=env)
    err = r.stderr.decode("latin1"); rows = re.findall(r"^CARET(?:ROW|RUNG) (.*)$", err, re.M)
    if r.returncode: return None, "refused %d: " % r.returncode + " ".join(l for l in err.split("\n") if not l.startswith("CARET")).strip()[:160], rows
    c = open(f, encoding="latin1").read(); s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c)); m = re.search(r"const size_t start_max = (\w+)", c)
    return c, "/".join((s.get("ENGINE", ""), s.get("DFA_SCAN", "none"), s.get("DFA_PREFILTER", "-"), s.get("DFA_MATCH", "-"), s.get("COMPOUND", "none"), s.get("ENGINE_SEL", ""), m[1] if m else "-")), rows
def one(a):
    p, tag = a; c, st, _ = emit(OLD, p); d, su, rows = emit(NEW, p)
    move = "same" if c == d and c is not None else "refused both" if c is None and d is None and st == su else "moved"
    if move == "moved" and c and d and c.replace("#include <string.h>\n", "") == d.replace("#include <string.h>\n", ""): move = "moved (an include)"
    row = rows[0] if rows else "no fork"
    if "does-not-fit" in rows: row = "does-not-fit"
    return p, tag, row, move, st, su
pop = census.population(None)
if "--only-anchor" in av: pop = [a for a in pop if "^" in re.sub(r"\[\^", "[", a[0]) or "\\A" in a[0] or "\\G" in a[0]]
t = collections.Counter(); eng = collections.Counter()
with open(OUT, "w", encoding="latin1") as f, ThreadPoolExecutor(int(opt("--jobs", "3"))) as ex:
    for p, tag, row, move, st, su in ex.map(one, pop):
        form = "split" if "/split/" in st else "-"
        t[row, move, form] += 1
        if row not in ("no-anchor", "no fork") or move.startswith("moved"): f.write("\t".join((row, move, tag, st, su, p)) + "\n")
        a, b = st.split("/")[0], su.split("/")[0]
        if a != b: eng[a[:30], b[:30]] += 1
print("# %d patterns, %s %s" % (len(pop), ENC, PRE))
for k, n in sorted(t.items()): print("%5d  row %-24s C %-20s %s" % (n, *k))
for k, n in sorted(eng.items()): print("%5d  engine %s -> %s" % (n, *k))
