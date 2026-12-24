#!/usr/bin/env python3
"""respell.py PCREC [--jobs J] [--every K] -- cure (a) with today's compiler: the patterns on the attempt scan that try every
position, with `^` spelled as the lookbehind it is (`(?<![\\s\\S])`; under (?m) `(?<![^\\n])`, and unless a byte must follow it also not at the end). For each: the route it
then takes, object size, instructions over an ordinary text and over the text each reads worst, and
every span of a find-all compared on 400 random texts. Verdict FAIL on a different answer."""
import collections, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import census
MLINE = r"(?<![^\n])"
BOT, MBOT = r"(?<![\s\S])", r"(?:(?<![\s\S])|(?<=\n)(?!\z))"


def respell(p):
    if re.search(r"\\Q|\(\?#|\(\?\(|\(\?[a-z]*-[a-z]*m", p): return None
    lead = re.match(r"\(\?[a-z]*m[a-z]*\)", p)
    if re.search(r"\(\?\^?[a-z]*m", p) and not (lead and len(re.findall(r"\(\?\^?[a-z]*m", p)) == 1): return None
    try: consumes = census.sp.parse(p).getwidth()[0] > 0    # then no match begins at the very end: (?!\\z) says nothing
    except Exception: consumes = False
    out, i, cls, n = "", 0, False, 0
    while i < len(p):
        c = p[i]
        if c == "\\":
            if p[i + 1:i + 2] == "A" and not cls: out += BOT; n += 1
            else: out += p[i:i + 2]
            i += 2; continue
        if cls:
            if c == "]": cls = False
        elif c == "[":
            cls = True; m = re.match(r"\[\^?\]?", p[i:]); out += m[0]; i += len(m[0]); continue
        elif c == "^":
            if p[i + 1:i + 2] in tuple("*+?{"): return None
            out += (MLINE if consumes and re.match(r"[A-Za-z0-9 ](?![*?{])", p[i + 1:]) else MBOT) if lead else BOT; n += 1; i += 1; continue
        out += c; i += 1
    return out if n else None


def sh(a, t=120):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=t, errors="replace")
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 124, "", "")


def route(p, d):
    r = subprocess.run(["timeout", "20", PCREC, "-p", "rx", "--features", "all", "-fno-comments", "-o", d + "/r.c", "--pattern", p.encode("latin1")], capture_output=True)
    if r.returncode: return None
    c = open(d + "/r.c", encoding="latin1").read()
    st = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c))
    m = re.search(r"const size_t start_max = (\w+);", c)
    return st.get("ENGINE", "") + "/" + st.get("DFA_SCAN", "none"), m[1] if m else "-", c


def one(a):
    p, tag = a
    d = tempfile.mkdtemp(prefix="reread.rs.")
    r = route(p, d)
    if not r or not r[0].endswith("/attempt"): return None
    if r[1] != "subject_length": return ("one attempt",)
    q = respell(p)
    if not q: return ("not respelled", tag, r[0], p)
    s = route(q, d)
    if not s: return ("refused", tag, r[0], p)
    if s[0].endswith("/attempt"): return ("still attempt", tag, r[0], p)
    b = sh(["bash", HERE + "/mkcmp.sh", d, PCREC, p, q])
    if b.returncode: return ("nobuild", tag, r[0], p)
    size = open(d + "/size").read().split()
    rng = random.Random(p)
    ts, _, _ = census.texts(p, r[2], rng)
    alpha = "".join("%02x" % x for x in sorted({b for t in ts for b in t[1][:3]})[:24])
    z = sh([d + "/cmp", "fuzz", alpha, "400", "5"])
    t = sh([d + "/cmp", "file", TEXT])
    m = re.search(r"before (\d+) after (\d+)", t.stdout)
    bad = z.returncode == 1 or t.returncode == 1
    w = (0, 0)
    for u in sorted({t[1:] for t in ts}, key=len)[:40]:
        y = sh([d + "/cmp", "find", "-", census.hx(u[0]), census.hx(u[1]), "8192"], 20)
        k = re.search(r"before (\d+) after (\d+)", y.stdout)
        if k and int(k[1]) > w[0]: w = (int(k[1]), int(k[2]))
        bad |= y.returncode == 1
    o = (int(m[1]), int(m[2])) if m else (0, 0)
    return ("DIFFERENT" if bad else "same answers", tag, r[0] + " -> " + s[0], *size, "%d" % o[0], "%d" % o[1], "%d" % w[0], "%d" % w[1], p)


if __name__ == "__main__":
    av = sys.argv[1:]
    opt = lambda k, d: av[av.index(k) + 1] if k in av else d
    PCREC = av[0]
    TEXT = tempfile.mkdtemp(prefix="reread.txt.") + "/text"
    with open(TEXT, "wb") as f:
        b = b"".join(open(os.path.join(census.ROOT, "docs/spec", x), "rb").read() for x in ("tuning.md", "match_api.md", "limits.md"))
        f.write(b[:262144])
    pats = [av[i + 1] for i, x in enumerate(av) if x == "--pat"]
    pop = [(p, "arg") for p in pats] or [(p, t) for p, t in census.population(None) if "^" in p or "\\A" in p][::int(opt("--every", "1"))]
    t = collections.Counter(); done = []
    with ThreadPoolExecutor(int(opt("--jobs", "3"))) as ex:
        for r in ex.map(one, pop):
            if not r: continue
            t[r[0]] += 1
            if len(r) > 1: print("\t".join(map(str, r)), flush=True)
            if len(r) > 5: done.append(r)
    med = lambda v: sorted(v)[len(v) // 2] if v else 0
    if done:
        print("# size after/before: median %.2f; ordinary text: median %.2f, worst %.2f; worst text: median %.3f" % (
            med([int(r[4]) / int(r[3]) for r in done]), med([int(r[6]) / max(1, int(r[5])) for r in done]), max(int(r[6]) / max(1, int(r[5])) for r in done), med([int(r[8]) / max(1, int(r[7])) for r in done])))
    for k, n in t.most_common(): print("#", n, k)
    print("respell: %s (%d compared, %d different)" % ("FAIL" if t["DIFFERENT"] or not done else "OK", len(done), t["DIFFERENT"]))
    sys.exit(1 if t["DIFFERENT"] or not done else 0)
