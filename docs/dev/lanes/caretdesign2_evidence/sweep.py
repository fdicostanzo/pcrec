"""sweep.py ENC OUTDIR BINDIR -- every corpus and realistic pattern with today's compiler (BINDIR/old) and the trials: rm (the two remodels alone), uf (the floor
in the composite), uf2 (and in the character walk), new (the feature). One line per pattern that moves or whose NFA holds a start anchor:
row, moved-by, stamps today, stamps new, why refused, pattern. Counts on stdout."""
import sys, subprocess, os, re, collections, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence"); import census
enc, out, B = sys.argv[1:4]; TMP = tempfile.mkdtemp(prefix="sweep.", dir=os.environ["TMPDIR"]); loc = threading.local()
PRE = sys.argv[4] if len(sys.argv) > 4 else ""
def e(c, p):
    if not hasattr(loc, "d"): loc.d = tempfile.mkdtemp(dir=TMP)
    f = loc.d + "/rx.c"
    r = subprocess.run(["timeout", "60", B + "/" + c, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", f, "--pattern", (PRE + p).encode("latin1")],
                       capture_output=True, env=dict(os.environ, CARET_TRACE="1"))
    er = r.stderr.decode("latin1"); rows = re.findall(r"^CARET(?:ROW|RUNG) (.*)$", er, re.M)
    return (open(f, encoding="latin1").read() if r.returncode == 0 else None), " ".join(l for l in er.split("\n") if l and not l.startswith("CARET"))[:200], rows
K = ("ENGINE", "DFA_SCAN", "DFA_PREFILTER", "REQ_WHY", "REQ_HANDOFF", "DFA_START", "COMPOUND", "DFA_MATCH")
def st(c, er):
    if c is None: return "refused: " + er
    s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c)); return "/".join(s.get(k, "-") for k in K)
INC = "#include <string.h>\n"
def one(a):
    p, tag = a; o, eo, _ = e("old", p); mv = []; d = {}
    for v in ("rm", "uf", "uf2", "new"):
        c, er, rows = e(v, p); d[v] = c
        if c != o or (c is None and er != eo): mv.append(v)
    row = rows[0] if rows else "no fork"
    if "does-not-fit" in rows: row = "does-not-fit"
    if mv == ["new"] and o and c and o.replace(INC, "") == c.replace(INC, ""): mv = ["include"]
    line = lambda a, b: sorted(set(b.split("\n")) - set(a.split("\n")))
    only = all(o and d[v] and [x.strip() for x in line(o, d[v])] == ["search_from = handoff_position;"] and len(d[v].split("\n")) == len(o.split("\n")) + 1 for v in ("uf", "uf2") if v in mv)
    return p, tag, row, ",".join(mv) or "-", st(o, eo), st(c, er), ("one line" if only and {"uf", "uf2"} & set(mv) else "-")
t = collections.Counter(); pop = census.population(None)
with open(out + "/sweep_" + enc + ".tsv", "w", encoding="latin1") as f, ThreadPoolExecutor(2) as ex:
    for p, tag, row, mv, a, b, only in ex.map(one, pop):
        t[row, mv, only, "split" if "/split/" in a else "", "internal error" if "internal" in b else "", a.split("/")[0][:8] + ">" + b.split("/")[0][:8]] += 1
        if row not in ("no-anchor", "no fork") or mv != "-": f.write("\t".join((row, mv, tag, a, b, p)) + "\n")
print("#", enc, len(pop), "patterns")
for k, n in sorted(t.items()): print("%5d " % n, *k, sep="\t")
