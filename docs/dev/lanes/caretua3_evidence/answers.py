#!/usr/bin/env python3
"""answers.py BIN ENC OPTS PATTERNS [--n TEXTS] [--moved-only] [--shard I/N] -- the one-pass `^` search against libpcre2.

BIN holds old (the compiler before the unit) and new (this one under its lever). PATTERNS: hex patterns a line (gen.py), or a
sweep.py TSV whose `moved` lines are read. For each pattern whose artifact the lever moves (every pattern without --moved-only):
  a search from every start and a match-here at every position, all captures compared; the find-all iterator from 0 and from one
  later start against PCRE2's own loop (an empty match is retried NOTEMPTY_ATSTART | ANCHORED).
Texts: random over the pattern's own characters, half of them with a sample of the pattern planted. The expectation is
libpcre2's alone; where the trial differs, today's artifact is asked too, and a wrong answer both give is counted apart.
Exit 1 on any answer only the trial gets wrong, or a pattern only the trial refuses."""
import collections, ctypes, ctypes.util, os, random, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence")
import census
av = sys.argv[1:]; N = 40; shard = (0, 1); only = "--moved-only" in av; av = [a for a in av if a != "--moved-only"]
if "--n" in av: i = av.index("--n"); N = int(av[i + 1]); del av[i:i + 2]
if "--shard" in av: i = av.index("--shard"); shard = tuple(map(int, av[i + 1].split("/"))); del av[i:i + 2]
BIN, ENC, OPTS, FILE = av; OPTS = [] if OPTS == "-" else OPTS.split(",")
if FILE.endswith(".tsv"): pats = [l.rstrip("\n").split("\t", 5)[5] for l in open(FILE, encoding="latin1") if l.startswith("moved\t")]
else: pats = [bytes.fromhex(l).decode("latin1") for l in open(FILE)]
pats = pats[shard[0]::shard[1]]
L = ctypes.CDLL(ctypes.util.find_library("pcre2-8") or "libpcre2-8.so.0"); V = ctypes.c_void_p; Z = ctypes.c_size_t; U = ctypes.c_uint32
L.pcre2_compile_8.restype = V; L.pcre2_compile_8.argtypes = [ctypes.c_char_p, Z, U, V, V, V]
L.pcre2_match_data_create_from_pattern_8.restype = V; L.pcre2_match_data_create_from_pattern_8.argtypes = [V, V]
L.pcre2_match_8.argtypes = [V, ctypes.c_char_p, Z, Z, U, V, V]; L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(ctypes.c_ssize_t); L.pcre2_get_ovector_pointer_8.argtypes = [V]
L.pcre2_get_ovector_count_8.restype = U; L.pcre2_get_ovector_count_8.argtypes = [V]; L.pcre2_code_free_8.argtypes = [V]; L.pcre2_match_data_free_8.argtypes = [V]
ANCHORED, AGAIN = 0x80000000, 0x80000008
TMP = tempfile.mkdtemp(prefix="ans.", dir=os.environ["TMPDIR"])
DRV = r'''
int ask_n(void) { return RX_NCAPS; }
long ask_match(const unsigned char *s, size_t n, size_t p, ptrdiff_t (*c)[2]) { rx_ctx x = {0}; x.subject = s; x.len = n; x.pos = p; return rx_match_caps(&x, c); }
long ask_match0(const unsigned char *s, size_t n, size_t p) { rx_ctx x = {0}; x.subject = s; x.len = n; x.pos = p; return rx_match(&x); }
long ask_all(const unsigned char *s, size_t n, size_t p, ptrdiff_t (*o)[2], long max) {
    rx_iter it = RX_ITER_INIT(s, n); ptrdiff_t c[RX_NCAPS][2]; long k = 0; rx_iter_at(&it, p);
    while (k < max && rx_next(&it, c)) { o[k][0] = c[0][0]; o[k][1] = c[0][1]; k++; }
    return it.rc < 0 ? it.rc : k; }
'''


def build(cc, pb, d):
    os.mkdir(d); f = d + "/rx.c"
    r = subprocess.run(["timeout", "60", BIN + "/" + cc, "-p", "rx", "--features", "all", "-fno-comments", "-e", ENC] + OPTS + ["-o", f, "--pattern", pb], capture_output=True)
    if r.returncode: return None, r.stderr.decode("latin1").strip()[:140], ""
    t = open(f, encoding="latin1").read()
    return f, r.stderr.decode("latin1"), t


def load(f):
    with open(f, "a") as h: h.write(DRV)
    so = f[:-4] + "x.so"
    subprocess.run(["gcc", "-O1", "-w", "-shared", "-fPIC", "-o", so, f], check=True, capture_output=True)
    l = ctypes.CDLL(so); l.rx_search.argtypes = [ctypes.c_char_p, Z, Z, V]; l.ask_match.argtypes = [ctypes.c_char_p, Z, Z, V]; l.ask_match.restype = ctypes.c_long
    l.ask_match0.argtypes = [ctypes.c_char_p, Z, Z]; l.ask_match0.restype = ctypes.c_long; l.ask_all.argtypes = [ctypes.c_char_p, Z, Z, V, ctypes.c_long]; l.ask_all.restype = ctypes.c_long
    return l


def texts(p, rng):
    base = re.sub(r"\\x\{?\w+\}?|\\[A-Za-z]|\(\?[^)]*?[:)=!]|\(\*\w+\)", "", p)
    al = [c for c in dict.fromkeys(re.findall(r"[ -~]", base)) if c.isalnum() or c in " ,;/#-"][:6] + ["\n", " ", "a", "b"] + (["\u00e9", "\u20ac"] if ENC == "utf8" else ["\xe9"])
    q = re.sub(r"\\x\{(\w+)\}", lambda m: re.escape(chr(int(m[1], 16) & 255)), p); q = re.sub(r"\(\?[a-z]+\)|\(\*\w+\)|\\[KG]", "", q).replace("\\z", "\\Z")
    try: tree = census.sp.parse(q)
    except Exception: tree = None
    junk = lambda k: "".join(rng.choice(al) for _ in range(rng.randrange(0, k)))
    for i in range(N):
        s = junk(9)
        if tree is not None and i % 2:
            try: g = census.gen(tree, rng).decode("latin1")[:60]
            except Exception: g = ""
            if i % 4 == 3 and g: j = rng.randrange(len(g)); g = g[:j] + rng.choice(al + [""]) + g[j + 1:]
            s = rng.choice(["", "", "\n", junk(4)]) + g + junk(4)
        yield s.encode("utf8" if ENC == "utf8" else "latin1", "replace")


def one(a):
    i, p = a; pb = p.encode("latin1"); d = TMP + "/%d" % i; os.mkdir(d)
    f, er, t = build("new", pb, d + "/n"); g, _, to = build("old", pb, d + "/o")
    if not f: return ("refused by both" if not g else "REFUSED BY THE LEVER ONLY"), p, er, 0, 0
    if only and t == to: return "not moved", p, "", 0, 0
    e = ctypes.c_int(); o = Z(); co = L.pcre2_compile_8(pb, len(pb), 0x80000 if ENC == "utf8" else 0, ctypes.byref(e), ctypes.byref(o), None)
    if not co: return "libpcre2 refuses", p, str(e.value), 0, 0
    m = L.pcre2_match_data_create_from_pattern_8(co, None); ov = L.pcre2_get_ovector_pointer_8(m); lib = load(f); old = [None]
    k = min(lib.ask_n(), L.pcre2_get_ovector_count_8(m)); buf = (ctypes.c_ssize_t * 4096)(); q = hits = 0; w = ""; bad = both = 0
    def caps(x): return tuple((x[2 * j], x[2 * j + 1]) if x[2 * j] >= 0 else None for j in range(k))
    def pc(s, fr, fl): return caps(ov) if L.pcre2_match_8(co, s, len(s), fr, fl, m, None) >= 0 else None
    step = (lambda s, j: next((x for x in range(j + 1, len(s)) if s[x] & 0xC0 != 0x80), len(s))) if ENC == "utf8" else (lambda s, j: j + 1)
    def everything(s, fr):
        out = []; x = pc(s, fr, 0)
        while x:
            b, en = x[0]; out.append((b, en))
            if len(out) >= 60: break
            if b != en: x = pc(s, en, 0) if en <= len(s) else None; continue
            if en >= len(s): break
            x = pc(s, en, AGAIN) or pc(s, step(s, en), 0)
        return out
    def got(l, kind, s, fr):
        if kind == "search": r = l.rx_search(s, len(s), fr, buf); return caps(buf) if r == 1 else None if r == 0 else r
        if kind == "match": r = l.ask_match(s, len(s), fr, buf); r0 = l.ask_match0(s, len(s), fr); return ("two answers", r, r0) if r != r0 else (r, caps(buf)) if r >= 0 else None if r == -1 else r
        r = l.ask_all(s, len(s), fr, buf, 60); return [(buf[2 * j], buf[2 * j + 1]) for j in range(r)] if r >= 0 else r
    rng = random.Random(p)
    for s in texts(p, rng):
        starts = [x for x in range(len(s) + 1) if ENC != "utf8" or x == len(s) or s[x] & 0xC0 != 0x80]
        asks = [("search", x) for x in starts] + [("match", x) for x in starts] + [("all", 0), ("all", rng.choice(starts))]
        for kind, fr in asks:
            if kind == "search": x = pc(s, fr, 0); hits += x is not None
            elif kind == "match": x = pc(s, fr, ANCHORED); x = (x[0][1] - fr, x) if x and x[0][1] >= fr else None
            else: x = everything(s, fr)
            y = got(lib, kind, s, fr); q += 1
            if x == y: continue
            if old[0] is None: old[0] = load(g) if g else False
            z = got(old[0], kind, s, fr) if old[0] else "refused"
            if z == y: both += 1; continue
            bad += 1; w = w or "%s %s from %d: pcre2 %s, trial %s, today %s" % (kind, s.hex(), fr, x, y, z)
    L.pcre2_match_data_free_8(m); L.pcre2_code_free_8(co)
    return "WRONG" if bad else "same (some wrong as today's)" if both else "same", p, w or (both and "%d answers wrong today too" % both) or "", q, hits


t0 = time.time(); t = collections.Counter(); Q = nohit = 0; rc = 0; shown = collections.Counter()
with ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as ex:
    for k, p, w, q, h in ex.map(one, enumerate(pats)):
        t[k] += 1; Q += q; nohit += q > 0 and h == 0; shown[k] += 1
        if k.isupper() or k.startswith("REFUSED"): rc = 1; print(k, p.encode("latin1").hex(), p[:200], w, sep="\t")
        elif w and k not in ("refused by both", "libpcre2 refuses") and shown[k] <= 12: print("  note", k, p[:120], w, sep="\t")
print("ANSWERS COMPLETE: %s %s, %d patterns, %d questions, %s, no text held a match: %d, %.0f s" % (ENC, " ".join(OPTS) or "default", len(pats), Q, dict(sorted(t.items())), nohit, time.time() - t0))
sys.exit(rc)
