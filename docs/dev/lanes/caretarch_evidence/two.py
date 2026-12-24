#!/usr/bin/env python3
"""two.py OLD NEW [--jobs J] [--enc byte|utf8] [--pat P]... [--rest N/K] -- the `^` row, tried: OLD is today's compiler, NEW the
prototype (row_patch.py). Population: every corpus and realistic pattern with a `^` or `\\A` whose OLD artifact takes the attempt
scan. One line each: class (one = one attempt, line = `(?m)^` on every branch as the jump's stamp says, some = every position),
forms before and after, object bytes, instructions (find-all and one call over 256 KiB of the specification text; the text the
pattern reads worst, 8 KiB; one match-here in 16 KiB), and every answer compared (search from every start, match at every
position, find-all) on random texts. --rest: instead, compile the patterns WITHOUT a start anchor both ways, every K-th from N, and count
different C files. rc 1 on a different answer."""
import collections, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reread_evidence"))
import census


def sh(a, t=60):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=t, errors="replace")
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 124, "", "")


def emit(cc, p, out):
    r = subprocess.run(["timeout", "20", cc, "-p", "rx", "--features", "all", "-fno-comments", *ENC, "-o", out, "--pattern", p.encode("latin1")], capture_output=True)
    return None if r.returncode else open(out, encoding="latin1").read()


def jump(c):
    """--jump: what the search kit's planned one-byte rule for a stay loop would write (R-54 step U5: `memchr`), by hand."""
    k = 0
    for m in re.finditer(r"static const unsigned char (\w+_forward_stay\d+)\[256\] = \{([^}]*)\}", c):
        v = [int(x) for x in re.findall(r"\d+", m[2])]
        if v.count(0) != 1: continue
        loop = re.compile(r"while \(\((?:scan_position \+ 1|scan_position) < subject_length\) && \(" + m[1] + r"\[subject\[scan_position\]\]\)\) \{\s*scan_position\+\+;\s*\}")
        c, n = loop.subn("if (scan_position + 1 < subject_length && subject[scan_position] != %d) { const void *q_ = memchr(subject + scan_position, %d, subject_length - 1 - scan_position); scan_position = q_ ? (size_t)((const unsigned char *)q_ - subject) : subject_length - 1; }" % (v.index(0), v.index(0)), c); k += n
    return ("#include <string.h>\n" + c, k)


def st(c):
    s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c))
    return "/".join((s.get("ENGINE", ""), s.get("DFA_SCAN", "none"), s.get("DFA_PREFILTER", "-"), s.get("DFA_MATCH", "-")))


def nums(t, k):
    m = re.search(k + r".*?before (\d+) after (\d+)", t)
    return (int(m[1]), int(m[2])) if m else (0, 0)


def one(a):
    p, tag = a
    d = tempfile.mkdtemp(prefix="caret.")
    os.mkdir(d + "/o")
    o = emit(OLD, p, d + "/o/rx.c")
    if o is None: return ("refused before",)
    split = '#define RX_COMPOUND "split"' in o   # --class split: the compound of [MATCH-SPLIT], whose parts take the attempt scan
    if split != (CLS == "split") or not split and '"attempt"' not in o: return ("not the attempt scan",)
    m = re.search(r"const size_t start_max = (\w+)", o)
    cls = "some" if m and m[1] == "subject_length" else "one"
    if cls == "some" and re.search(r'RX_DFA_PREFILTER "memchr"', o): cls = "line"
    if split: cls = "split"
    n = emit(NEW, p, d + "/rx.c")
    if n is None: return ("REFUSED", cls, tag, st(o), p)
    if st(n).split("/")[1] == "attempt": return ("stays", cls, tag, st(o), p)
    if CLS and cls != CLS: return ("skipped",)
    nj = "-"
    if JUMP: n, nj = jump(n); open(d + "/rx.c", "w", encoding="latin1").write(n)
    b = sh(["sh", "-c", 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && gcc -O2 -w -I. -c rx.c -o m.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && size o.o m.o | awk \'NR>1{print $1+$2}\' > sz && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" o.o m.o -o cmp', "sh", d, HERE + "/two_drv.c"])
    if b.returncode: return ("nobuild", cls, tag, st(o), p, b.stderr[-300:])
    sz = open(d + "/sz").read().split()
    rng = random.Random(p)
    ts = census.texts(p, o, rng)[0] + census.texts(p, n, rng)[0]
    alpha = "".join("%02x" % x for x in sorted({b for t in ts for b in t[1][:3]} | {10, 97})[:24])
    bad = False
    f = sh([d + "/cmp", "file", TEXT]); z = sh([d + "/cmp", "fuzz", alpha, "300", "5"]); h = sh([d + "/cmp", "match", "78", "16384"])
    bad = 1 in (f.returncode, z.returncode, h.returncode)
    w = (0, 0)
    for u in sorted({t[1:] for t in ts}, key=len)[:30]:
        y = sh([d + "/cmp", "find", "-", census.hx(u[0]), census.hx(u[1]), "8192"], 20)
        k = nums(y.stdout, "all"); bad |= y.returncode == 1
        if max(k) > max(w): w = k
    if z.returncode not in (0, 1): bad = True
    return ("DIFFERENT" if bad else "same", cls, tag, st(o) + " -> " + st(n) + (" jumps %s" % nj if JUMP else ""), *sz, *nums(f.stdout, "all"), *nums(f.stdout, "call"), *w, *nums(h.stdout, "match"), p)


if __name__ == "__main__":
    av = sys.argv[1:]; opt = lambda k, d: av[av.index(k) + 1] if k in av else d
    OLD, NEW = av[:2]; ENC = ["-e", opt("--enc", "byte")]
    JUMP, CLS = "--jump" in av, opt("--class", "")
    pop = census.population(None)
    if "--rest" in av:
        i, k = map(int, opt("--rest", "0/1").split("/")); t = collections.Counter()
        def cmp(a):
            d = tempfile.mkdtemp(prefix="caret.r."); (os.mkdir(d + "/o"), os.mkdir(d + "/n")); x, y = emit(OLD, a[0], d + "/o/a.c"), emit(NEW, a[0], d + "/n/a.c")
            if x is None and y is None: return "refused both"
            return "identical" if x is not None and y is not None and x == y else ("MOVED" + ("+" if x and '"attempt"' in x else "")) + "\t" + a[0]
        sel = [a for a in pop if "^" not in re.sub(r"\[\^", "[", a[0]) and "\\A" not in a[0]][i::k]
        with ThreadPoolExecutor(int(opt("--jobs", "3"))) as ex:
            for r in ex.map(cmp, sel):
                t[r.split("\t")[0]] += 1
                if r.startswith("MOVED"): print(r)
        print("#", len(sel), dict(t)); sys.exit(0)
    TEXT = tempfile.mkdtemp(prefix="caret.txt.") + "/text"
    with open(TEXT, "wb") as f: f.write(b"".join(open(os.path.join(census.ROOT, "docs/spec", x), "rb").read() for x in ("tuning.md", "match_api.md", "limits.md"))[:262144])
    pop = [(av[i + 1], "arg") for i, x in enumerate(av) if x == "--pat"] or [a for a in pop if "^" in a[0] or "\\A" in a[0]]
    t = collections.Counter(); bad = 0
    with ThreadPoolExecutor(int(opt("--jobs", "3"))) as ex:
        for r in ex.map(one, pop):
            t[r[:2]] += 1; bad |= r[0] == "DIFFERENT"
            if len(r) > 2: print("\t".join(map(str, r)), flush=True)
    for k, v in sorted(t.items()): print("#", v, *k)
    sys.exit(1 if bad else 0)
