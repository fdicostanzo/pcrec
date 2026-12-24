"""orc2.py OUT ENC MODE LISTFILE [N] -- own oracle check on the sources run.py kept: search from every start with ALL captures, match-here at every
position; nothing is set apart. LISTFILE: idx TAB pattern."""
import ctypes, ctypes.util, os, random, re, subprocess, sys
out, enc, mode, lst = sys.argv[1:5]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 200
L = ctypes.CDLL(ctypes.util.find_library("pcre2-8") or "libpcre2-8.so.0"); V = ctypes.c_void_p; S = ctypes.c_size_t; U = ctypes.c_uint32; UNSET = (1 << 64) - 1
L.pcre2_compile_8.restype = V; L.pcre2_compile_8.argtypes = [ctypes.c_char_p, S, U, V, V, V]
L.pcre2_match_data_create_from_pattern_8.restype = V; L.pcre2_match_data_create_from_pattern_8.argtypes = [V, V]
L.pcre2_match_8.argtypes = [V, ctypes.c_char_p, S, S, U, V, V]; L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(S); L.pcre2_get_ovector_pointer_8.argtypes = [V]
class Rc(ctypes.Structure): _fields_ = [("subject", ctypes.c_char_p), ("len", S), ("pos", S), ("pad", ctypes.c_char * 512)]
tot = dict(same=0, diff=0, nobuild=0, orc=0); Q = hits = 0; lo = 99; hi = 0
for l in open(lst, encoding="latin1"):
    i, p = l.rstrip("\n").split("\t"); d = "%s.d/%s_%s" % (out, i, mode); pb = p.encode("latin1")
    if subprocess.run(["gcc", "-O1", "-w", "-shared", "-fPIC", "-o", d + "/x.so", d + "/rx.c"], capture_output=True).returncode: tot["nobuild"] += 1; print("nobuild", p); continue
    nc = int(re.search(r"#define RX_NCAPS (\d+)", open(d + "/rx.c").read() + open(d + "/rx.h").read())[1])
    lib = ctypes.CDLL(d + "/x.so"); f = lib.rx_search; f.argtypes = [ctypes.c_char_p, S, S, V]; f.restype = ctypes.c_int
    mh = lib.rx_match; mh.argtypes = [V]; mh.restype = ctypes.c_ssize_t
    e = ctypes.c_int(); o = S(); co = L.pcre2_compile_8(pb, len(pb), 0x80000 if enc == "utf8" else 0, ctypes.byref(e), ctypes.byref(o), None)
    if not co: tot["orc"] += 1; print("oracle refuses", e.value, p); continue
    m = L.pcre2_match_data_create_from_pattern_8(co, None); ov = L.pcre2_get_ovector_pointer_8(m); rng = random.Random("u" + p); buf = (ctypes.c_ssize_t * 512)()
    al = list("aabbcfoox1 \n\n9,AB") + (["\u00e9", "\u00a1", "\u20ac", "\u017f"] if enc == "utf8" else ["\xe9"]); w = ""; ds = dm = 0
    for t in range(N):
        n = rng.choice([0, 1, 2, 3, 4, 5, 6, 8, 10, 14, 20]); sb = "".join(rng.choice(al + ["ab", "foo"]) for _ in range(n)).encode("utf8" if enc == "utf8" else "latin1"); lo = min(lo, len(sb)); hi = max(hi, len(sb))
        for fr in range(len(sb) + 1):
            if enc == "utf8" and fr < len(sb) and sb[fr] & 0xC0 == 0x80: continue
            r = L.pcre2_match_8(co, sb, len(sb), fr, 0, m, None); x = [-1 if ov[k] == UNSET or (k >= 2 * r) else ov[k] for k in range(2 * nc)] if r > 0 else r
            g = f(sb, len(sb), fr, buf); y = list(buf[:2 * nc]) if g >= 1 else (-1 if g == 0 else "err%d" % g)
            r = L.pcre2_match_8(co, sb, len(sb), fr, 0x80000000, m, None); u = ov[1] - fr if r > 0 else -1; z = mh(ctypes.byref(Rc(sb, len(sb), fr))); Q += 2; hits += r > 0
            if x != y: ds += 1; w = w or "search %s from %d: pcre2 %s, got %s" % (sb.hex(), fr, x, y)
            if u != z: dm += 1; w = w or "match %s at %d: pcre2 %s, got %s" % (sb.hex(), fr, u, z)
    tot["diff" if ds + dm else "same"] += 1
    if ds + dm: print("DIFF", p, "search %d match %d" % (ds, dm), w, sep="\t")
print("#", out, mode, tot, "questions", Q, "match-here hits", hits, "subject bytes %d..%d" % (lo, hi))
