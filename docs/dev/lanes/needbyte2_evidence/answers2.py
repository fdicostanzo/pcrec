#!/usr/bin/env python3
"""answers2.py REF_PCREC NEW_PCREC SCRATCH (MOVERS.tsv | SEED COUNT) -- answers of NEW (ASan, UBSan) against REF and
libpcre2 10.46, `rx_search` from every character start of every text. With SEED COUNT: COUNT generated patterns whose
NEW artifact takes the landmark walk and tests a byte in it."""
import concurrent.futures as cf, json, os, random, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import price2 as P

DRV = r"""
#include "rx.h"
#include <stdio.h>
#include <stdlib.h>
int main(int c, char **v)
{
    FILE *f = fopen(v[1], "rb");
    unsigned n;
    int u8 = v[2][0] == '1';
    (void)c;
    while (fread(&n, 4, 1, f) == 1) {
        unsigned char *s = malloc(n ? n : 1);
        if (n && fread(s, 1, n, f) != n) return 9;
        for (unsigned i = 0; i <= n; i++) {
            if (u8 && i < n && (s[i] & 0xC0) == 0x80) continue;
            ptrdiff_t p[RX_NCAPS + 1][2];
            int r = (int)rx_search(s, n, i, p);
            if (r == 1) printf("%td,%td ", p[0][0], p[0][1]);
            else printf("%d ", r);
        }
        puts("");
        free(s);
    }
    return 0;
}
"""
ref, new, scratch = sys.argv[1:4]
D = tempfile.mkdtemp(prefix="ans.", dir=scratch)
open(D + "/d.c", "w").write(DRV)
PRE = ["", "", "", "(?<=x)", "(?<=[a;])", "(?<!a)", r"\b", r"\B", "(?m)^", "(?i)"]
BODY = ["[a-z]+", "a*", "a+?", "[a-c]{1,3}", "[a-z]*b", r"\w{2}", "(?:ab|c)+", "", "(?>a+)", "[^@]+", r"\d*", "(?:a{0,2}b)+"]
LM = ["@", "@", "q", "-", "[@;]", "@@", ";a", "Q", "[q-s]"]
TAIL = ["x", "xyz", "[^;]*;", "(?:a|b)*z", "a{1,3}[^a]", r"[a-z.]+\.[a-z]", "(?=x)", "(?!y)x", r"\bx", "(?:x|y)*;", "[a-z]*xy",
        "x$", r"x\b", "(?:@x)+", ".*?z", "(?<=@)x", "xé", "(?:xz|yz)", "x?;"]


def cc(exe, pat, enc, d, san):
    os.mkdir(d)
    r = subprocess.run([exe, "-p", "rx", "--features", "all", "-e", enc, "-o", d + "/rx.c", "--pattern", pat], capture_output=True)
    if r.returncode: return None
    src = open(d + "/rx.c", encoding="latin1").read()
    if san is None: return src
    subprocess.run(["nice", "gcc", "-O1", "-w", *san, "-I" + d, D + "/d.c", d + "/rx.c", "-o", d + "/x"], check=True)
    return src


def texts(p, u8, rng):
    c, enc = P.comp(p, u8), "utf8" if u8 else "latin1"
    u = P.unit(p, u8, rng)
    al = [x.encode(enc) for x in "ab@x;zq-Q y.é1\n"]
    T = [b""]
    for _ in range(150):
        few = rng.sample(al, rng.choice((1, 2, 2, 3, 5, 8)))
        T.append(b"".join(rng.choice(few) for _ in range(rng.randint(1, 16))))
    for _ in range(120):
        T.append(b"".join(rng.choice([u or b"a@", rng.choice(al) * rng.randint(0, 3)]) for _ in range(rng.randint(1, 5))))
    for _ in range(14):         # long enough for the walk's count to matter: past a 32nd, and short of it
        few = rng.sample(al, rng.randint(1, 3))
        t = rng.choice([b"", b"a@", b"xq"]) + rng.choice(few) * rng.randint(0, 150)
        t += b"".join(rng.choice(few) for _ in range(rng.randint(0, 200))) + rng.choice([b"", u or b"", b";", b"x"])
        T.append(t)
    return c, T


def one(ix):
    i, (enc, pat) = ix
    p, u8, d = pat.encode("latin1"), enc == "utf8", "%s/%d" % (D, i)
    s = cc(new, p, enc, d, ["-fsanitize=address,undefined", "-fno-sanitize-recover=all"])
    if s is None: return pat, "refused", 0, 0
    cc(ref, p, enc, d + "r", [])
    c, T = texts(p, u8, random.Random(pat + enc))
    open(d + "/t", "wb").write(b"".join(len(t).to_bytes(4, "little") + t for t in T))
    o = [subprocess.run([x + "/x", d + "/t", "01"[u8]], capture_output=True, text=True, timeout=300) for x in (d, d + "r")]
    if o[0].returncode or o[1].returncode: return pat, "RUN " + o[0].stderr[:300] + o[1].stderr[:300], 0, 0
    if o[0].stdout != o[1].stdout: return pat, "REF differs", 0, 0
    n = m = 0
    for t, l in zip(T, o[0].stdout.splitlines()):
        g = iter(l.split())
        for at in range(len(t) + 1):
            if u8 and at < len(t) and t[at] & 0xC0 == 0x80: continue
            r = P.L8.pcre2_match_8(c[0], t, P.C.c_size_t(len(t)), P.C.c_size_t(at), P.C.c_uint32(0), c[1], None)
            w = "0"
            if r > 0:
                v = P.L8.pcre2_get_ovector_pointer_8(c[1])
                w = "%d,%d" % (v[0], v[1])
            n, m, h = n + 1, m + (r > 0), next(g)
            if h != w: return pat, "PCRE2 %r from %d: %s, here %s" % (t, at, w, h), n, m
    return pat, None, n, m


def generated(seed, count):
    rng, seen = random.Random(seed), set()
    while len(seen) < count:
        enc = rng.choice(("byte", "utf8"))
        body = rng.choice(PRE) + rng.choice(BODY) + rng.choice(LM) + "".join(rng.sample(TAIL, rng.choice((1, 1, 2))))
        pat = body.encode("utf8" if enc == "utf8" else "latin1").decode("latin1")
        if (enc, pat) in seen: continue
        d = tempfile.mkdtemp(dir=D)
        s = cc(new, pat.encode("latin1"), enc, d + "/g", None)
        if s and "lmwalk_read > lmwalk_pays" in s and P.comp(pat.encode("latin1"), enc == "utf8"): seen.add((enc, pat))
    return sorted(seen)


if sys.argv[4].isdigit(): pats = generated(int(sys.argv[4]), int(sys.argv[5]))
else: pats = [(l.split("\t")[0], json.loads(l.split("\t")[1])) for l in open(sys.argv[4]) if not l.startswith(("#", "enc\t"))]
with cf.ThreadPoolExecutor(int(os.environ.get("PROCS", 3))) as ex: R = list(ex.map(one, enumerate(pats)))
bad = [r for r in R if r[1]]
print("%d patterns, %d calls, %d with a match, %d patterns without one; %d bad" % (
    len(R), sum(r[2] for r in R), sum(r[3] for r in R), sum(not r[3] for r in R), len(bad)))
for r in bad[:20]: print(r)
