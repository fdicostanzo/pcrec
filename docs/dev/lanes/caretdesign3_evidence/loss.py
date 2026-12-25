"""loss.py BINDIR OUT ENC old A [B..] -- P-7 of revision 3: how much a moved pattern can lose outside our lists. caretdesign2's probe with bodies that end in a BYTE, a RUN and
a SET (r368 F4: every body of revision 2 ended in a byte or a set, so a lost test for a run could not show), and with the texts that go with a run: its bytes there and the run
not, once or everywhere. Find-all instructions of each trial over today's, answers compared. A line a pattern and trial: worst ratio, its text and counts, the worst of each kind.
THE KIND of a cell is read off the text's MATCH COUNT, not its name (r378): none; one (matches are under one per 200 bytes); long (one per 40 to 200 bytes); short (more often).
GROW=1: each pattern's three worst texts again at 4, 16 and 64 KiB, and a line where the trial's work grows faster than today's."""
import sys, subprocess, re, os, itertools, tempfile, statistics, collections
from concurrent.futures import ThreadPoolExecutor
B, OUT, ENC, old, *vs = sys.argv[1:]; H = os.path.dirname(os.path.abspath(__file__)); A = H + "/../caretarch_evidence/two_drv.c"
TMP = tempfile.mkdtemp(prefix="loss.", dir=os.environ["TMPDIR"]); N = 16384; GROW = os.environ.get("GROW") == "1"
SH = 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp'
heads = [("(?:^|,)", ","), ("(?:^|\\s)", " "), ("(?:^|x)", "x"), ("(?:^|\\W)", "="), ("(?:^|foo)", "foo"), ("(?:^|[ab])", "a")]
# class of the end, body, what its middle looks like, its end, a filler that is no match
bodies = [("byte", "[^,;]*;", "ab", ";", "."), ("byte", "q[^;]*;", "qa", ";", "q"), ("byte", "\\w+@\\w+", "ab", "@b", "a"), ("byte", "\"[^\"]*\"", "\"ab", "\"", "a"), ("byte", "k[^\\n]*!", "kb", "!", "k"),
          ("run", "a.*zz", "ab", "zz", "a"), ("run", "[^#]*##", "ab", "##", "b"), ("run", "\\s*#.*-->", "# ", "-->", " "), ("run", "[a-z ]*zq", "ab ", "zq", "z"), ("run", "y.*?end", "yb", "end", "y"),
          ("run", "id=\\d+;end", "id=1", ";end", "1"), ("run", "\\w+==", "ab", "==", "a"), ("run", "[^,]*\\r\\n", "ab", "\r\n", "b"),
          ("set", "[a-z]+[0-9]", "ab", "7", "a"), ("set", ".*=\\d", "=a", "=7", "=a"), ("set", "[^#]*#[a-z]", "ab", "#a", "#"), ("set", "q[^;!]*[;!]", "qa", ";", "q"), ("set", "\\w+\\s[0-9]", "ab", " 7", "a")]
if os.environ.get("FIXED") == "1":   # bodies of fixed width, for the window search (`cover`), which tests nothing in front
    bodies = [("run", "foobar", "fo", "foobar", "o"), ("run", "(?:cat|bat)s", "cat", "cats", "a"), ("run", "[a-z]==", "a=", "a==", "="), ("run", "\\d\\d-\\d\\d", "12", "12-34", "1"), ("set", "[ab][0-9][xy]", "a1", "a1x", "a"), ("byte", "[a-z]{3};", "abc", "abc;", "a")]
tails = ["", "(?:$|\\s)", "\\b", "(?=;)", "$"]
P = [(k, h + b + t, hs, m, e, f) for (h, hs), (k, b, m, e, f), t in itertools.product(heads, bodies, tails)]
def texts(hs, m, e, f, N):
    r = lambda u, n=N: (u * (n // len(u) + 1))[:n]
    for n, u in (("fill", f), ("mid", m), ("dot", ".")): yield "absent-" + n, hs + m + e + r(u); yield "absent0-" + n, r(u); yield "far-" + n, r(u) + hs + m + e; yield "front-" + n, e + hs + r(u)
    yield "cover-mid", hs + r(m) + e; yield "cover-fill", hs + r(f) + e
    line = lambda mid: hs + (mid * 80)[:max(len(mid), 78 - len(hs) - len(e))] + e + "\n"
    yield "lines", r(line(m)); yield "lines-fill", r(line(f))
    yield "dense", r(hs + m + e); yield "dense-sp", r(hs + m + e + " "); yield "words", r("see " + hs + m + e + " now ")
    yield "nohit", r(hs + m); yield "heads", r(hs)
    # what the end needs is there in part: its last byte once, its first once, each of them over and over
    for n, u in (("fill", f), ("mid", m), ("headmid", hs + m)): yield "part-last-" + n, r(u) + hs + m + e[-1]; yield "part-first-" + n, r(u) + hs + m + e[0]
    yield "partall-first", r(hs + m + e[0] + "."); yield "partall-last", r(hs + m + e[-1] + "."); yield "partall-semi", r(m + e[-1] + ";")
lost = []
def one(a):
    i, (kd, p, hs, m, e, f) = a; d = TMP + "/%d" % i; os.mkdir(d); res = {}
    tx = list(texts(hs, m, e, f, N)); [open(d + "/%s" % n, "w", newline="").write(t) for n, t in tx]
    for v in vs:
        w = d + "/" + v; os.makedirs(w + "/o")
        for b, o in ((old, w + "/o/rx.c"), (v, w + "/rx.c")):
            r = subprocess.run([B + "/" + b, "-p", "rx", "--features", "all", "-fno-comments", "-e", ENC, "-o", o, "--pattern", p], capture_output=True, text=True)
            if r.returncode: return kd, p, "refused by " + b + " " + r.stderr[:120], None
        s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', open(w + "/rx.c").read())); s0 = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', open(w + "/o/rx.c").read()))
        if open(w + "/rx.c").read() == open(w + "/o/rx.c").read(): return kd, p, "not moved: " + s.get("DFA_SCAN", "-"), None
        subprocess.run(["sh", "-c", SH, "sh", w, A], check=True); row = {}
        def ask(n, pth):
            q = subprocess.run(["timeout", "60", w + "/cmp", "file", pth], capture_output=True, text=True).stdout; x = re.search(r"n (\d+) matches (\d+) before (\d+) after (\d+)( DIFF)?", q)
            if not x: lost.append((p, n)); return (1, 0, False, "void")
            z, c = int(x[1]), int(x[2])
            return (int(x[3]), int(x[4]), bool(x[5]), "none" if not c else "one" if z > 200 * c else "long" if z >= 40 * c else "short")
        for n, _ in tx: row[n] = ask(n, d + "/" + n)
        gr = []
        if GROW:
            for n in sorted(row, key=lambda n: -row[n][1] / max(1, row[n][0]))[:3]:
                g = []
                for z in (4096, 16384, 65536):
                    open(d + "/g", "w", newline="").write(dict(texts(hs, m, e, f, z))[n]); x = ask(n, d + "/g"); g.append(x[:2])
                gr.append((n, g))
        res[v] = ("/".join(s.get(k, "-") for k in ("ENGINE", "DFA_SCAN", "DFA_PREFILTER", "REQ_WHY", "REQ_RUN")) + " was " + s0.get("DFA_SCAN", "-") + "/" + s0.get("REQ_RUN", "-"), row, gr)
    return kd, p, "", res
S = {v: collections.defaultdict(list) for v in vs}; bad = 0; why = collections.Counter(); up = []
with open(OUT, "w") as f, ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
    for kd, p, w, res in ex.map(one, enumerate(P)):
        why[kd, w.split(":")[0].split(" ")[0] or "moved"] += 1
        if res is None: f.write("%s\t%s\t%s\n" % (kd, p, w)); continue
        for v, (st, row, gr) in res.items():
            rt = {n: x[1] / max(1, x[0]) for n, x in row.items()}; bad += any(x[2] for x in row.values()); top = max(rt, key=rt.get); by = collections.defaultdict(float)
            for n, x in rt.items():
                if row[n][3] != "void": by[row[n][3]] = max(by[row[n][3]], x)
            for k, x in by.items(): S[v][k].append((x, p, k))
            S[v]["ends in a " + kd].append((rt[top], p, top)); S[v]["ALL"].append((rt[top], p, top))
            f.write("%s\t%s\t%s\t%s\tworst %.2f on %s (%d -> %d)\t%s\n" % (kd, p, v, st, rt[top], top, *row[top][:2], " ".join("%s=%.2f" % z for z in by.items())))
            for n, g in gr:
                q = [b / max(1, a) for a, b in g]; f.write("  grow %s %s\t%s\n" % (v, n, " ".join("%d->%d=%.2f" % (a, b, b / max(1, a)) for a, b in g)))
                if q[2] > q[0] * 1.25: up.append((q[2] / q[0], v, p, n, g))
print(ENC, len(P), "patterns", {"%s %s" % k: n for k, n in sorted(why.items())}, "answers different:", bad)
print("cells with no reading:", len(lost), lost[:5])
for v in vs:
    for k, l in S[v].items():
        x = [a for a, _, _ in l]; print("%-5s %-15s n %d median of worst %.2f  max %.2f  over 1.5: %d, 4: %d, 10: %d  at %s on %s" % (v, k, len(x), statistics.median(x), max(x), sum(a > 1.5 for a in x), sum(a > 4 for a in x), sum(a > 10 for a in x), max(l)[1], max(l)[2]))
if GROW:
    print("ratio at 64 KiB over ratio at 4 KiB above 1.25:", len(up))
    for u in sorted(up, reverse=True)[:25]: print("  x%.2f %s %s on %s %s" % u)
