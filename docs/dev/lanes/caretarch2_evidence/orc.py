#!/usr/bin/env python3
"""orc.py NEW ENC [--n TEXTS] (--file DRILL.tsv ROW,ROW.. | PATTERN...) -- libpcre2 (independent) against the trial compiler NEW: a search from
every start, a match-here at every position (PCRE2_ANCHORED), on random subjects over the pattern's own characters. --n default 300. A pattern
starting `(*UCP)` also gets non-ASCII letters and a non-letter. Prints each pattern that differs with its first witness, then the totals.
Known and set apart: a match-here difference on a split artifact (K243, today's bug)."""
import ctypes, ctypes.util, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
av = sys.argv[1:]; N = 300
if "--n" in av: i = av.index("--n"); N = int(av[i + 1]); del av[i:i + 2]
new, enc = av[:2]; pats = av[2:]
if pats[0] == "--file":
    rows = pats[2].split(","); pre = pats[3] if len(pats) > 3 else ""
    pats = [pre + l.rstrip("\n").split("\t")[5] for l in open(pats[1], encoding="latin1") if l.split("\t")[0] in rows]
L = ctypes.CDLL(ctypes.util.find_library("pcre2-8") or "libpcre2-8.so.0"); V = ctypes.c_void_p; S = ctypes.c_size_t; U = ctypes.c_uint32
L.pcre2_compile_8.restype = V; L.pcre2_compile_8.argtypes = [ctypes.c_char_p, S, U, V, V, V]
L.pcre2_match_data_create_from_pattern_8.restype = V; L.pcre2_match_data_create_from_pattern_8.argtypes = [V, V]
L.pcre2_match_8.argtypes = [V, ctypes.c_char_p, S, S, U, V, V]; L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(S); L.pcre2_get_ovector_pointer_8.argtypes = [V]
class Rc(ctypes.Structure): _fields_ = [("subject", ctypes.c_char_p), ("len", S), ("pos", S), ("pad", ctypes.c_char * 512)]
TMP = tempfile.mkdtemp(prefix="caret2o.")
def one(a):
    i, p = a; pb = p.encode("latin1"); d = TMP + "/%d" % i; os.mkdir(d)
    r = subprocess.run(["timeout", "30", new, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", d + "/rx.c", "--pattern", pb], capture_output=True)
    if r.returncode: return "refused", p, r.stderr.decode("latin1").strip()[:140], 0
    if subprocess.run(["gcc", "-O1", "-w", "-shared", "-fPIC", "-o", d + "/x.so", d + "/rx.c"], capture_output=True).returncode: return "nobuild", p, "", 0
    split = b'RX_COMPOUND "split"' in open(d + "/rx.c", "rb").read()
    lib = ctypes.CDLL(d + "/x.so"); f = lib.rx_search; f.argtypes = [ctypes.c_char_p, S, S, V]; f.restype = ctypes.c_int
    mh = lib.rx_match; mh.argtypes = [V]; mh.restype = ctypes.c_ssize_t
    e = ctypes.c_int(); o = S(); co = L.pcre2_compile_8(pb, len(pb), 0x80000 if enc == "utf8" else 0, ctypes.byref(e), ctypes.byref(o), None)
    if not co: return "oracle refuses", p, str(e.value), 0
    m = L.pcre2_match_data_create_from_pattern_8(co, None); ov = L.pcre2_get_ovector_pointer_8(m); rng = random.Random(p); q = 0
    base = re.sub(r"\\x\{?\w+\}?|\\[A-Za-z]|\(\?[^)]*?[:)=!]|\(\*\w+\)", "", p)
    al = [ch for ch in dict.fromkeys(re.findall(r"[ -~]", base)) if ch.isalnum() or ch in " ,;/#-"][:7] + ["\n", " ", "a", "1"]
    if enc == "utf8": al += ["\u00e9", "\u00e9", "\u00a1", "\u20ac"]
    words = re.findall(r"[A-Za-z]{2,}", base)[:6]; buf = (ctypes.c_ssize_t * 512)(); ds = dm = 0; w = ""
    for _ in range(N):
        sb = "".join(rng.choice(al + words) for _ in range(rng.randrange(0, 8))).encode("utf8" if enc == "utf8" else "latin1")
        for fr in range(len(sb) + 1):
            if enc == "utf8" and fr < len(sb) and sb[fr] & 0xC0 == 0x80: continue
            r = L.pcre2_match_8(co, sb, len(sb), fr, 0, m, None); x = (ov[0], ov[1]) if r >= 0 else None
            g = f(sb, len(sb), fr, buf); y = (buf[0], buf[1]) if g >= 1 else None if g == 0 else g
            r = L.pcre2_match_8(co, sb, len(sb), fr, 0x80000000, m, None); u = ov[1] - fr if r >= 0 and ov[1] >= fr else -1
            rc = Rc(sb, len(sb), fr); z = mh(ctypes.byref(rc)); q += 2
            if x != y:
                ds += 1; w = w or "search %s from %d: pcre2 %s, trial %s" % (sb.hex(), fr, x, y)
            if u != z: dm += 1; w = w or "match %s at %d: pcre2 %s, trial %s" % (sb.hex(), fr, u, z)
    k = "same" if not ds + dm else "K243 match-here only" if split and not ds else "DIFFERENT"
    return k, p, ("search %d, match-here %d; " % (ds, dm) + w) if ds + dm else "", q
t = {}; Q = 0
with ThreadPoolExecutor(2) as ex:
    for k, p, w, q in ex.map(one, enumerate(pats)):
        t[k] = t.get(k, 0) + 1; Q += q
        if k != "same": print(k, p[:200], w, sep="\t")
print("#", len(pats), "patterns,", Q, "questions,", dict(sorted(t.items()))); sys.exit(1 if t.get("DIFFERENT") else 0)
