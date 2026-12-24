#!/usr/bin/env python3
"""orc.py OLD NEW ENC [--n TEXTS] (--file DRILL.tsv ROW,ROW.. | PATTERN...) -- libpcre2 (independent) against the trial compiler NEW: a search from
every start, a match-here at every position (PCRE2_ANCHORED), on random subjects over the pattern's own characters
(--n, default 300) and on half as many PLANTED ones: a match drawn from the pattern itself, look-behinds included, whole or damaged by one
character, between random pieces (r332 G1). A pattern
starting `(*UCP)` also gets non-ASCII letters and a non-letter. Prints each pattern that differs with its first witness and what
today's compiler answers there, then the totals, with the patterns no text of which held a match. K243 is set apart by its recorded WITNESSES
(pattern, subject, position), never by the artifact's shape."""
import ctypes, ctypes.util, os, random, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "reread_evidence")); import census
K243 = {(p, b"xxxxxba\n", i) for p in (r"(?:^|b)a$", r"^a$|ba$", r"(?:^|b)a\z") for i in range(5)}
from concurrent.futures import ThreadPoolExecutor
av = sys.argv[1:]; N = 300
if "--n" in av: i = av.index("--n"); N = int(av[i + 1]); del av[i:i + 2]
old, new, enc = av[:3]; pats = av[3:]
if pats[0] == "--file":
    rows = pats[2].split(","); pre = pats[3] if len(pats) > 3 else ""
    pats = [pre + l.rstrip("\n").split("\t")[5] for l in open(pats[1], encoding="latin1") if l.split("\t")[0] in rows]
L = ctypes.CDLL(ctypes.util.find_library("pcre2-8") or "libpcre2-8.so.0"); V = ctypes.c_void_p; S = ctypes.c_size_t; U = ctypes.c_uint32
L.pcre2_compile_8.restype = V; L.pcre2_compile_8.argtypes = [ctypes.c_char_p, S, U, V, V, V]
L.pcre2_match_data_create_from_pattern_8.restype = V; L.pcre2_match_data_create_from_pattern_8.argtypes = [V, V]
L.pcre2_match_8.argtypes = [V, ctypes.c_char_p, S, S, U, V, V]; L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(S); L.pcre2_get_ovector_pointer_8.argtypes = [V]
class Rc(ctypes.Structure): _fields_ = [("subject", ctypes.c_char_p), ("len", S), ("pos", S), ("pad", ctypes.c_char * 512)]
TMP = tempfile.mkdtemp(prefix="caret3o.")
def planted(p, rng, enc):
    """A sample of the pattern, as text: \\x{..} written out, option settings and what python cannot read left out."""
    q = re.sub(r"\\x\{(\w+)\}", lambda m: re.escape(chr(int(m[1], 16) & 255)), p); q = re.sub(r"\(\?[a-z]+\)|\(\*\w+\)|\\[KG]", "", q).replace("\\z", "\\Z")
    try: t = census.sp.parse(q)
    except Exception: return None
    return lambda: census.gen(t, rng).decode("latin1")
def so(cc, pb, enc, d):
    os.mkdir(d); r = subprocess.run(["timeout", "30", cc, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", d + "/rx.c", "--pattern", pb], capture_output=True)
    if r.returncode or subprocess.run(["gcc", "-O1", "-w", "-shared", "-fPIC", "-o", d + "/x.so", d + "/rx.c"], capture_output=True).returncode: return None, r
    lib = ctypes.CDLL(d + "/x.so"); lib.rx_search.argtypes = [ctypes.c_char_p, S, S, V]; lib.rx_search.restype = ctypes.c_int; lib.rx_match.argtypes = [V]; lib.rx_match.restype = ctypes.c_ssize_t
    return lib, r
def one(a):
    i, p = a; pb = p.encode("latin1"); d = TMP + "/%d" % i; os.mkdir(d)
    lib, r = so(new, pb, enc, d + "/n"); was, _ = so(old, pb, enc, d + "/o")
    if not lib: return "refused" if r.returncode else "nobuild", p, r.stderr.decode("latin1").strip()[:140], 0
    f, mh = lib.rx_search, lib.rx_match
    e = ctypes.c_int(); o = S(); co = L.pcre2_compile_8(pb, len(pb), 0x80000 if enc == "utf8" else 0, ctypes.byref(e), ctypes.byref(o), None)
    if not co: return "oracle refuses", p, str(e.value), 0
    m = L.pcre2_match_data_create_from_pattern_8(co, None); ov = L.pcre2_get_ovector_pointer_8(m); rng = random.Random(p); q = 0
    base = re.sub(r"\\x\{?\w+\}?|\\[A-Za-z]|\(\?[^)]*?[:)=!]|\(\*\w+\)", "", p)
    al = [ch for ch in dict.fromkeys(re.findall(r"[ -~]", base)) if ch.isalnum() or ch in " ,;/#-"][:7] + ["\n", " ", "a", "1"]
    if enc == "utf8": al += ["\u00e9", "\u00e9", "\u00a1", "\u20ac"]
    words = re.findall(r"[A-Za-z]{2,}", base)[:6]; buf = (ctypes.c_ssize_t * 512)(); ds = dm = hits = 0; w = ""
    draw = planted(p, rng, enc); junk = lambda k: "".join(rng.choice(al + words) for _ in range(rng.randrange(0, k)))
    for i in range(N + N // 2):
        sb = junk(8)
        if i >= N and draw:
            g = draw()
            if i % 3 == 2 and g: j = rng.randrange(len(g)); g = g[:j] + rng.choice(al + [""]) + g[j + 1:]
            sb = junk(4) + g + junk(3)
        sb = sb.encode("utf8" if enc == "utf8" else "latin1")
        for fr in range(len(sb) + 1):
            if enc == "utf8" and fr < len(sb) and sb[fr] & 0xC0 == 0x80: continue
            r = L.pcre2_match_8(co, sb, len(sb), fr, 0, m, None); x = (ov[0], ov[1]) if r >= 0 else None; hits += r >= 0
            g = f(sb, len(sb), fr, buf); y = (buf[0], buf[1]) if g >= 1 else None if g == 0 else g
            r = L.pcre2_match_8(co, sb, len(sb), fr, 0x80000000, m, None); u = ov[1] - fr if r >= 0 and ov[1] >= fr else -1
            rc = Rc(sb, len(sb), fr); z = mh(ctypes.byref(rc)); q += 2
            if x != y:
                ds += 1; w = w or "search %s from %d: pcre2 %s, trial %s, today %s" % (sb.hex(), fr, x, y, was and (was.rx_search(sb, len(sb), fr, buf), buf[0], buf[1]))
            if u != z and (p, sb, fr) not in K243: dm += 1; w = w or "match %s at %d: pcre2 %s, trial %s, today %s" % (sb.hex(), fr, u, z, was and was.rx_match(ctypes.byref(Rc(sb, len(sb), fr))))
    k = "same" if not ds + dm else "DIFFERENT"
    if not hits: NOHIT.append(p)
    return k, p, ("search %d, match-here %d; " % (ds, dm) + w) if ds + dm else "", q
t = {}; Q = 0; NOHIT = []
with ThreadPoolExecutor(2) as ex:
    for k, p, w, q in ex.map(one, enumerate(pats)):
        t[k] = t.get(k, 0) + 1; Q += q
        if k != "same": print(k, p[:200], w, sep="\t")
print("#", len(pats), "patterns,", Q, "questions,", dict(sorted(t.items())), "no text held a match:", sorted(NOHIT)); sys.exit(1 if t.get("DIFFERENT") else 0)
