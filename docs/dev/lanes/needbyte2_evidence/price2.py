#!/usr/bin/env python3
"""price2.py -- [K249] what the landmark walk's early test costs and gains, in instructions, against main.

    price2.py OUT.json MOVERS.tsv SCRATCH NAME=PCREC[,ENV=V..] ...     (the first NAME is the control)

Every mover of MOVERS.tsv (`enc<TAB>"pattern"<TAB>scan`) is compiled by each NAME and run over the texts of
`texts()`: sparse ones (no landmark, ONE, two, one every 200 bytes, one ahead of a long run), dense ones, the needed
byte absent, just ahead or once at the end, prose; at 1, 16 and 64 KiB, and over 16, 32 and 64 bytes."""
import collections, ctypes as C, json, os, random, re, subprocess, sys, tempfile
import concurrent.futures as cf
import re._parser as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(HERE + "/../../../..")
L8 = C.CDLL("libpcre2-8.so.0")
L8.pcre2_compile_8.restype = L8.pcre2_match_data_create_from_pattern_8.restype = C.c_void_p
L8.pcre2_get_ovector_pointer_8.restype = C.POINTER(C.c_size_t)
KIB = (1024, 16384, 65536)
SHORT = (16, 32, 64)


def comp(p, u8):
    e, o = C.c_int(), C.c_size_t()
    r = L8.pcre2_compile_8(p, C.c_size_t(len(p)), C.c_uint32(0x00080000 if u8 else 0), C.byref(e), C.byref(o), None)
    return r and (C.c_void_p(r), C.c_void_p(L8.pcre2_match_data_create_from_pattern_8(C.c_void_p(r), None)))


def match(c, s):
    if L8.pcre2_match_8(c[0], s, C.c_size_t(len(s)), C.c_size_t(0), C.c_uint32(0), c[1], None) <= 0:
        return None
    v = L8.pcre2_get_ovector_pointer_8(c[1])
    return v[0], v[1]


def inn(a, c):
    neg = hit = False
    for x in a:
        k = str(x[0])
        if k == "NEGATE": neg = True
        elif k == "LITERAL": hit |= x[1] == c
        elif k == "RANGE": hit |= x[1][0] <= c <= x[1][1]
        elif k == "CATEGORY":
            n, ch = str(x[1]), chr(c)
            w = ch.isalnum() or ch == "_"
            v = ch.isdigit() if "DIGIT" in n else ch.isspace() if "SPACE" in n else w
            hit |= v != ("_NOT_" in n)
    return hit != neg


def gen(t, rng):
    o = ""
    for op, a in t:
        op = str(op)
        if op == "LITERAL": o += chr(a)
        elif op == "NOT_LITERAL": o += "b" if a != 98 else "c"
        elif op == "ANY": o += rng.choice("ab1 ")
        elif op == "IN":
            pool = [c for c in "abcxyz019_ -.@;XYZ\n" if inn(a, ord(c))]
            pool += [chr(x[1]) for x in a if str(x[0]) == "LITERAL"] + [chr(x[1][0]) for x in a if str(x[0]) == "RANGE"]
            o += rng.choice(pool or ["a"])
        elif op in ("MAX_REPEAT", "MIN_REPEAT", "POSSESSIVE_REPEAT"):
            for _ in range(rng.randint(a[0], min(int(a[1]), a[0] + 3))): o += gen(a[2], rng)
        elif op == "SUBPATTERN": o += gen(a[-1], rng)
        elif op == "ATOMIC_GROUP": o += gen(a, rng)
        elif op == "BRANCH": o += gen(rng.choice(a[1]), rng)
        elif op == "ASSERT" and a[0] < 0: o += gen(a[1], rng)
    return o


def unit(p, u8, rng):
    """the shortest generated text that holds a match, or None"""
    c, enc = comp(p, u8), "utf8" if u8 else "latin1"
    try: t = sp.parse(p.decode(enc))
    except Exception: t = None
    lits = re.sub(rb"\\[a-zA-Z]|[\\()\[\]{}?*+|^$.]", b" ", p).replace(b" ", b"") or b"a"
    best = None
    for i in range(900):
        try: s = gen(t, rng).encode(enc, "replace") if t and i % 3 else None
        except Exception: s = None
        if s is None: s = bytes(rng.choice(lits + b"a x") for _ in range(rng.randint(1, 10)))
        s = rng.choice([b"", b"", b" ", b"x", b"a", b"\n"]) + s
        if match(c, s) and (best is None or len(s) < len(best)): best = s
    return best


def texts(lm, need, u):
    """name -> text; `lm` the landmark's byte, `need` the bytes a match needs beside it, `u` a unit that matches"""
    raw = open(ROOT + "/docs/dev/decisions.md", "rb").read()[:65536]
    raw = bytes(b if b < 128 else 32 for b in raw)
    L = bytes([lm])
    q = bytes([need[0]]) if need else b"~"
    T = collections.OrderedDict()
    for n in KIB + SHORT:
        pr = raw[:n].replace(L, b" ")
        rep = lambda x: (x * (n // len(x) + 1))[:n]
        f = b"a" + L + b" "
        T["prose", n] = raw[:n]
        T["none", n] = pr
        T["one", n] = (f + pr)[:n]
        T["one-mid", n] = (pr[:n // 2] + f + pr)[:n]
        T["two", n] = (f + pr[:n // 3] + f + pr)[:n]
        T["two-near", n] = (b"a" + L + f + pr)[:n]
        T["many", n] = b"".join(f + pr[i:i + 197] for i in range(0, n, 197))[:n]
        T["one-run", n] = (b"a" * (n // 2) + L + q * n)[:n]        # a long walk back, then the needed byte alone
        T["lm-need", n] = (L + q * n)[:n]                          # ONE landmark, dense in the needed byte
        T["two-need", n] = (f + q * (n // 2) + f + q * n)[:n]
        T["absent", n] = rep(b"a" + L)                             # K249: landmarks alone
        T["absent-run", n] = ((b"x" if b"x" != q else b"a") + L * n)[:n]
        T["ahead", n] = rep(b"a" + L + b" " + q + b" ")
        T["end", n] = rep(b"a" + L)[:n - 1] + q
        T["end-prose", n] = (T["many", n].replace(q, b" ")[:n - 1] + q) if need else T["many", n]
        if u:
            T["dense", n] = rep(u)
            T["words", n] = rep(b"the quick " + u + b" of a row ")
            T["sparse", n] = b"".join(pr[i:i + 400] + b" " + u + b" " for i in range(0, n, 400))[:n]
            T["match-end", n] = (T["many", n].replace(q, b" ") if need else T["many", n])[:max(n - len(u), 0)] + u
    rng = random.Random(lm)
    for j in range(60):                         # random texts of random segments, for the worst case
        n = int(2 ** rng.uniform(4, 16))
        seg = [b"a", b"a" + L, L, q, b" ", b"a" * rng.randint(2, 300), q * rng.randint(2, 300)] + ([u] if u else [])
        pick, t = rng.sample(seg, rng.randint(1, 4)), b""
        while len(t) < n:
            if rng.random() < 0.1: t += raw[len(t):len(t) + rng.randint(1, 2000)].replace(L, b" ")
            else: t += rng.choice(pick) * rng.randint(1, 40)
        T["rand%d" % j, n] = t[:n]
    for n in KIB + SHORT + (262144,):           # the reach guard: two landmarks touch, then the forward scan (r348 F1)
        for h in ("a", "e") + (("z",) if u else ()):
            h = h.encode() + L
            T["guard-" + h[:1].decode(), n] = (h + h + b"-" * n)[:n - 1] + q
        T["paid-guard", n] = (b"b" * (n // 32 + 8) + L + b" e" + L + b"e" + L + b"-" * n)[:n - 1] + q     # r348 F3
        if u:                                   # ONE landmark, and it matches (r348 F4)
            T["one-match-front", n] = (u + pr + b" " * n)[:n]
            T["one-match-end", n] = (b" " * n)[:max(n - len(u) - 1, 0)] + b" " + u
    return T


def main():
    out, movers, scratch = sys.argv[1:4]
    ver = [(v.split("=", 1)[0], v.split("=", 1)[1].split(",")) for v in sys.argv[4:]]
    rows = [l.rstrip("\n").split("\t") for l in open(movers) if not l.startswith(("#", "enc"))]
    rows = [(r[0], json.loads(r[1])) for r in rows if r[2] == "landmark-walk"]

    def one(ix):
        i, (enc, pat) = ix
        p, d = pat.encode("latin1"), tempfile.mkdtemp(prefix="p%d." % i, dir=scratch)
        src = {}
        for name, (exe, *env) in ver:
            os.mkdir(d + "/" + name)
            subprocess.run([exe, "-p", "rx", "--features", "all", "-e", enc, "-o", "%s/%s/rx.c" % (d, name),
                            "--pattern", p], check=True, capture_output=True,
                           env={**os.environ, **dict(x.split("=") for x in env)})
            src[name] = open("%s/%s/rx.c" % (d, name), encoding="latin1").read()
            subprocess.run(["nice", "gcc", "-O2", "-w", "-I%s/%s" % (d, name), HERE + "/price2.c",
                            "%s/%s/rx.c" % (d, name), "-o", "%s/%s/x" % (d, name)], check=True)
        b = src[ver[0][0]]
        m = re.search(r"memchr\(subject \+ landmark_position, (\d+)", b)
        if m: lm = int(m[1])
        else: lm = [int(x) for x in re.search(r"landmark_bytes\[256\] = \{(.*?)\}", b, re.S)[1].replace("\n", "").split(",") if x.strip()].index(1)
        run = re.search(r'RX_REQ_RUN "([^"@/]*)', b)[1]
        by = re.search(r'RX_REQ_BYTE "(\d+)"', b)
        cand = [int(x, 16) for x in re.findall("..", re.sub(r"\[.*?\]", "", run))] if run != "none" else []
        need = [x for x in ([int(by[1])] if by else []) + cand[::-1] if x != lm]
        T = texts(lm, need, unit(p, enc == "utf8", random.Random(i)))
        fs = []
        for k, t in enumerate(T.values()):
            fs.append("%s/t%d" % (d, k))
            open(fs[-1], "wb").write(t)
        res = {}
        for name, _ in ver:
            o = subprocess.run(["%s/%s/x" % (d, name)] + fs, capture_output=True, check=True).stdout.split(b"\n")
            res[name] = [tuple(map(int, x.split())) for x in o if x]
        same = all([x[0] for x in res[n]] == [x[0] for x in res[ver[0][0]]] for n in res)
        why = {n: re.search(r'RX_REQ_WHY "(.*?)"', src[n])[1] for n in src}
        return dict(enc=enc, pat=pat, lm=lm, need=need, same=same, why=why, texts=["%s/%d" % k for k in T], res=res)
    with cf.ThreadPoolExecutor(int(os.environ.get("PROCS", 3))) as ex:
        R = list(ex.map(one, enumerate(rows)))
    json.dump(R, open(out, "w"))
    print(len(R), "patterns, matches equal on", sum(r["same"] for r in R))


if __name__ == "__main__":
    main()
