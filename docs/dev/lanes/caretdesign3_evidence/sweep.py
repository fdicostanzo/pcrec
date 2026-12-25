"""sweep.py ENC OUT.tsv BINDIR -- every corpus and realistic pattern: today (BINDIR/old), the feature denied by its lever (off), revision 2 (rev2), revision 3 (new). One line
for each pattern whose NFA holds a start anchor or that moves: row, moved-by, tag, stamps today, stamps new, pattern. Counts on stdout. Six columns, as price.py and orc.py read them."""
import sys, subprocess, os, re, collections, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence"); import census
enc, out, B = sys.argv[1:4]; TMP = tempfile.mkdtemp(prefix="sweep.", dir=os.environ["TMPDIR"]); loc = threading.local()
def e(c, p):
    if not hasattr(loc, "d"): loc.d = tempfile.mkdtemp(dir=TMP)
    f = loc.d + "/rx.c"
    r = subprocess.run(["timeout", "60", B + "/" + c, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", f, "--pattern", p.encode("latin1")], capture_output=True, env=dict(os.environ, CARET_TRACE="1"))
    er = r.stderr.decode("latin1"); rows = re.findall(r"^CARET(?:ROW|RUNG) (.*)$", er, re.M)
    return (open(f, encoding="latin1").read() if r.returncode == 0 else None), " ".join(l for l in er.split("\n") if l and not l.startswith("CARET"))[:200], rows
K = ("ENGINE", "DFA_SCAN", "DFA_PREFILTER", "REQ_WHY", "REQ_RUN", "COMPOUND", "DFA_MATCH")
def st(c, er):
    if c is None: return "refused: " + er
    s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c)); return "/".join(s.get(k, "-") for k in K)
INC = "#include <string.h>\n"
def one(a):
    p, tag = a; o, eo, _ = e("old", p); mv = []
    for v in ("off", "rev2", "new"):
        c, er, rows = e(v, p)
        if c != o or (c is None and er != eo): mv.append("include" if o and c and o.replace(INC, "") == c.replace(INC, "") else v)
    row = rows[0] if rows else "no fork"; end = [r for r in rows if r not in ("no-anchor", "gstart", "pinned", "line-start", "does-not-fit", "ordinary", "any-anchor")]
    if "does-not-fit" in rows: row = "does-not-fit"
    return p, tag, row, ",".join(mv) or "-", st(o, eo), st(c, er), (end or ["-"])[0]
t = collections.Counter(); pop = census.population(None)
with open(out, "w", encoding="latin1") as f, ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
    for p, tag, row, mv, a, b, end in ex.map(one, pop):
        sa, sb = (x.split("/")[1] if "/" in x else "-" for x in (a, b))
        t[row, mv, "ended by " + end, "scan moved" if sa != sb else ""] += 1
        if row not in ("no-anchor", "no fork") or mv != "-": f.write("\t".join((row, mv, tag + " " + end, a, b, p)) + "\n")
print("#", enc, len(pop), "patterns")
for k, n in sorted(t.items()): print("%5d " % n, *k, sep="\t")
