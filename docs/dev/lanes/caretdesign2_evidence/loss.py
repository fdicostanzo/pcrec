"""loss.py BINDIR OUT ENC old A [B..] -- how much a moved pattern can lose, outside our lists: generated patterns with `^` on some branches, each on texts
built against it (its needed byte absent, or only in front, or only at the end; one match that covers the text; matches back to back; words of the pattern
repeated). Find-all instructions of each trial over today's, answers compared. One line a pattern and trial: worst ratio over the texts, the text's name, its counts,
the same for the texts of one kind. Then the medians."""
import sys, subprocess, re, os, itertools, tempfile, statistics, collections
from concurrent.futures import ThreadPoolExecutor
B, OUT, ENC, old, *vs = sys.argv[1:]; H = os.path.dirname(os.path.abspath(__file__)); A = H + "/../caretarch_evidence/two_drv.c"
TMP = tempfile.mkdtemp(prefix="loss.", dir=os.environ["TMPDIR"]); N = 16384
SH = 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp'
heads = [("(?:^|,)", ","), ("(?:^|\\s)", " "), ("(?:^|x)", "x"), ("(?:^|\\W)", "="), ("(?:^|foo)", "foo"), ("(?:^|[ab])", "a")]
bodies = [("[^,;]*;", "ab", ";", "."), ("q[^;]*;", "qa", ";", "q"), ("[a-z]+[0-9]", "ab", "7", "a"), (".*=\\d", "=a", "=7", "=a"), ("\\w+@\\w+", "ab", "@b", "a"),
          ("[a-z ]*zq", "ab ", "zq", "z"), ("\"[^\"]*\"", "\"ab", "\"", "a"), ("k[^\\n]*!", "kb", "!", "k"), ("[^#]*#[a-z]", "ab", "#a", "#")]
tails = ["", "(?:$|\\s)", "\\b"]
P = [(h + b + t, hs, m, e, f) for (h, hs), (b, m, e, f), t in itertools.product(heads, bodies, tails)]
def texts(hs, m, e, f):
    r = lambda u, n=N: (u * (n // len(u) + 1))[:n]
    for n, u in (("fill", f), ("mid", m), ("dot", ".")): yield "absent-" + n, hs + m + e + r(u); yield "absent0-" + n, r(u); yield "far-" + n, r(u) + hs + m + e; yield "front-" + n, e + hs + r(u)
    yield "cover-mid", hs + r(m) + e; yield "cover-fill", hs + r(f) + e
    yield "dense", r(hs + m + e); yield "dense-sp", r(hs + m + e + " "); yield "words", r("see " + hs + m + e + " now ")
    yield "nohit", r(hs + m); yield "heads", r(hs)
def one(a):
    i, (p, hs, m, e, f) = a; d = TMP + "/%d" % i; os.mkdir(d); res = {}
    tx = list(texts(hs, m, e, f)); [open(d + "/%s" % n, "w").write(t) for n, t in tx]
    for v in vs:
        w = d + "/" + v; os.makedirs(w + "/o"); st = ""
        for b, o in ((old, w + "/o/rx.c"), (v, w + "/rx.c")):
            r = subprocess.run([B + "/" + b, "-p", "rx", "--features", "all", "-fno-comments", "-e", ENC, "-o", o, "--pattern", p], capture_output=True, text=True)
            if r.returncode: return p, "refused by " + b + " " + r.stderr[:120], None
        s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', open(w + "/rx.c").read())); s0 = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', open(w + "/o/rx.c").read()))
        if s0.get("DFA_SCAN") == s.get("DFA_SCAN"): return p, "not moved: " + s.get("DFA_SCAN", "-"), None
        subprocess.run(["sh", "-c", SH, "sh", w, A], check=True); row = {}
        for n, _ in tx:
            q = subprocess.run(["timeout", "60", w + "/cmp", "file", d + "/" + n], capture_output=True, text=True).stdout; x = re.search(r"before (\d+) after (\d+)( DIFF)?", q)
            row[n] = (int(x[1]), int(x[2]), bool(x[3])) if x else (1, 0, False)
        res[v] = ("/".join(s.get(k, "-") for k in ("DFA_SCAN", "DFA_PREFILTER", "REQ_WHY", "REQ_HANDOFF")), row)
    return p, "", res
kind = lambda n: n.split("-")[0].rstrip("0"); S = {v: collections.defaultdict(list) for v in vs}; bad = 0; why = collections.Counter()
with open(OUT, "w") as f, ThreadPoolExecutor(2) as ex:
    for p, w, res in ex.map(one, enumerate(P)):
        why[w.split(":")[0].split(" ")[0]] += 1
        if res is None: f.write("%s\t%s\n" % (p, w)); continue
        for v, (st, row) in res.items():
            rt = {n: b / max(1, a) for n, (a, b, _) in row.items()}; bad += any(x[2] for x in row.values()); top = max(rt, key=rt.get); by = collections.defaultdict(float)
            for n, x in rt.items(): by[kind(n)] = max(by[kind(n)], x)
            for k, x in by.items(): S[v][k].append((x, p))
            S[v]["ALL"].append((rt[top], p)); f.write("%s\t%s\t%s\tworst %.2f on %s (%d -> %d)\t%s\n" % (p, v, st, rt[top], top, *row[top][:2], " ".join("%s=%.2f" % z for z in by.items())))
print(ENC, len(P), "patterns", dict(why), "answers different:", bad)
for v in vs:
    for k, l in S[v].items():
        x = [a for a, _ in l]; print("%-7s %-8s n %d median of worst %.2f  max %.2f  over 1.5: %d, 4: %d, 10: %d  at %s" % (v, k, len(x), statistics.median(x), max(x), sum(a > 1.5 for a in x), sum(a > 4 for a in x), sum(a > 10 for a in x), max(l)[1]))
