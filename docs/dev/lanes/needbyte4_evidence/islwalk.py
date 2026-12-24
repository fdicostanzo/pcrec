#!/usr/bin/env python3
"""islwalk.py -- the character walk's start at the found word (D232): its answers and its prices.

    islwalk.py list    PCREC OUT.tsv SEED COUNT            the corpus's character walks and COUNT generated ones
    islwalk.py answers SCRATCH LIST.tsv REF NEW [SHARD/N]  answers of NEW (ASan, UBSan) against REF and libpcre2, every start
    islwalk.py stray   SCRATCH LIST.tsv REF NEW            the same with -fno-startpos-guard, every BYTE start, against REF
    islwalk.py price   SCRATCH LIST.tsv OUT.json NAME=PCREC ...   instructions of a find-all, a table of cells

REF is a compiler without the change (main's code with this branch's abi number, or the tree before the change)."""
import collections, concurrent.futures as cf, json, os, random, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../needbyte2_evidence")
import price2 as P

PROCS = int(os.environ.get("PROCS", 3))
PRE = ["", "", r"\b", r"\b", r"\b", r"\B", "(?<=x)", "(?<!é)", r"(?<=\s)", r"\b\w?", r"\b\w{2}", r"\b.{1,2}", r"\b(?:é|ab)?",
       r"\b[éx]", r"\b[^a]{0,3}", r"\bx*", r"(?<!\w)", r"\b\w+"]
WORD = ["foo", "foo", "ab", "é", "né", "x", "a€b", "ñandu", "oo", "f𝒳", "(?:foo|foobar)", "a[é€]o", "fo{2,3}"]
SUF = [r"\b", r"\b", r"\b", r"\B", r"\w*\b", r"\b\w+@", r"\b$", r"\b\z", r"\d*\b", r"\b.", r"\b(?:,| x)", r"(?:é|x)?\b", r"\b.*?;"]


def src_of(exe, enc, pat, *opt):
    r = subprocess.run([exe, "-p", "rx", "--features", "all", "-e", enc, *opt, "-o", "-", "--pattern", pat], capture_output=True)
    return r.stdout.decode("latin1") if r.returncode == 0 else None


def stamp(s, k):
    m = re.search(r'define RX_%s "(.*?)"' % k, s)
    return m[1] if m else "-"


def cmd_list(exe, out, seed, count):
    sys.path.insert(0, P.ROOT + "/scripts")
    import emit_sweep as E
    pats = sorted({x[2] for x in E.enumerate_corpus(exe, P.ROOT, 60)})
    pats = [p if isinstance(p, bytes) else p.encode("utf8", "surrogateescape") for p in pats]
    with cf.ThreadPoolExecutor(PROCS) as ex:
        S = list(ex.map(lambda p: src_of(exe, "utf8", p), pats))
    rows = [("corpus", p, s) for p, s in zip(pats, S) if s and stamp(s, "DFA_SCAN") == "char-step"]
    rng, seen = random.Random(int(seed)), {r[1] for r in rows}
    made = 0
    while made < int(count):
        p = ("(*UCP)" + rng.choice(["", "", "", "(?i)", "(?m)"]) + rng.choice(PRE) + rng.choice(WORD) + rng.choice(SUF)).encode()
        if p in seen: continue
        seen.add(p)
        s = src_of(exe, "utf8", p)
        if s and stamp(s, "DFA_SCAN") == "char-step" and P.comp(p, True): rows.append(("made", p, s)); made += 1
    with open(out, "w") as f:
        for w, p, s in rows:
            f.write("\t".join([w, json.dumps(p.decode("latin1")), stamp(s, "REQ_WHY"), stamp(s, "REQ_RUN"), stamp(s, "REQ_BYTE"), stamp(s, "REQ_HANDOFF")]) + "\n")
    print(len(rows), collections.Counter((r[0], stamp(r[2], "REQ_WHY"), stamp(r[2], "REQ_HANDOFF")) for r in rows))


DRV = r"""
#include "rx.h"
#include <stdio.h>
#include <stdlib.h>
int main(int c, char **v)
{
    FILE *f = fopen(v[1], "rb");
    unsigned n;
    int every = v[2][0] == '1';
    (void)c;
    while (fread(&n, 4, 1, f) == 1) {
        unsigned char *s = malloc(n ? n : 1);
        ptrdiff_t p[RX_NCAPS + 1][2];
        if (n && fread(s, 1, n, f) != n) return 9;
        for (unsigned i = 0; i <= n; i++) {
            if (!every && i < n && (s[i] & 0xC0) == 0x80) continue;
            int r = (int)rx_search(s, n, i, p);
            if (r == 1) printf("%td,%td ", p[0][0], p[0][1]);
            else printf("%d ", r);
        }
        rx_iter it = RX_ITER_INIT(s, n);
        for (unsigned k = 0; k <= 2 * n && rx_next(&it, p) > 0; k++) printf("| %td,%td ", p[0][0], p[0][1]);
        puts("");
        free(s);
    }
    return 0;
}
"""


def texts(p, rng):
    """(text, well formed) pairs: short random ones of the pattern's own letters, its unit beside letters, ill-formed ones"""
    u = P.unit(p, True, rng) or "foo".encode()
    al = [x.encode() for x in "fo ab x;é€n\n𝒳,@"] + [b"foo", b"foobar", b"ab", u, u]
    bad = [b"\x80", b"\xa9", b"\xc3", b"\xe2\x82", b"\xf0\x9d", b"\xff", b"\xc0\x80", b"\xed\xa0\x80", b"\xe2\x82f", b"\xf4\x90\x80\x80"]
    T = [(b"", True)]
    for i in range(200):
        few = rng.sample(al, rng.choice((1, 2, 3, 4, 6)))
        T.append((b"".join(rng.choice(few) for _ in range(rng.randint(1, 14))), True))
    for i in range(80):
        T.append((b"".join(rng.choice([u, u, rng.choice(al) * rng.randint(0, 3)]) for _ in range(rng.randint(1, 6))), True))
    for i in range(160):
        few = rng.sample(al, 2) + rng.sample(bad, 2) + [u]
        T.append((b"".join(rng.choice(few) for _ in range(rng.randint(1, 12))), False))
    return T


def build(exe, pat, d, san, *opt):
    os.mkdir(d)
    subprocess.run([exe, "-p", "rx", "--features", "all", "-e", "utf8", *opt, "-o", d + "/rx.c", "--pattern", pat], check=True, capture_output=True)
    open(d + "/d.c", "w").write(DRV)
    subprocess.run(["nice", "gcc", "-O1", "-w", *san, "-I" + d, d + "/d.c", d + "/rx.c", "-o", d + "/x"], check=True)


def cmd_answers(scratch, lst, ref, new, shard="0/1", stray=False):
    rows = [l.rstrip("\n").split("\t") for l in open(lst)]
    a, b = map(int, shard.split("/"))
    rows = [r for r in rows if r[2] in ("emitted", "set-leads")][a::b]
    D = tempfile.mkdtemp(prefix="ans.", dir=scratch)
    opt = ["-fno-startpos-guard"] if stray else []
    san = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all"]

    def one(ix):
        i, r = ix
        p, d = json.loads(r[1]).encode("latin1"), "%s/%d" % (D, i)
        build(new, p, d, san, *opt); build(ref, p, d + "r", [], *opt)
        T = texts(p, random.Random(r[1]))
        open(d + "/t", "wb").write(b"".join(len(t).to_bytes(4, "little") + t for t, _ in T))
        o = [subprocess.run([x + "/x", d + "/t", "01"[stray]], capture_output=True, text=True, timeout=300) for x in (d, d + "r")]
        if o[0].returncode or o[1].returncode: return r[1], "RUN " + o[0].stderr[:300] + o[1].stderr[:300], 0, 0, 0
        bad = [(t, x, y) for (t, _), x, y in zip(T, o[0].stdout.splitlines(), o[1].stdout.splitlines()) if x != y]
        if bad: return r[1], "REF differs on %d texts: %r new %s ref %s" % (len(bad), *bad[0]), 0, 0, 0
        n = m = q = 0
        c = P.comp(p, True)
        ci = L8comp(p)
        for (t, ok), l in zip(T, o[0].stdout.splitlines()):
            g = l.split("|")[0].split()
            pos = [i for i in range(len(t) + 1) if stray or i == len(t) or t[i] & 0xC0 != 0x80]
            assert len(pos) == len(g)
            n += len(g); m += sum("," in x for x in g)
            if stray: continue
            for at, h in zip(pos, g):
                k = c if ok else ci
                rc = P.L8.pcre2_match_8(k[0], t, P.C.c_size_t(len(t)), P.C.c_size_t(at), P.C.c_uint32(0), k[1], None)
                w = "0"
                if rc > 0:
                    v = P.L8.pcre2_get_ovector_pointer_8(k[1]); w = "%d,%d" % (v[0], v[1])
                q += 1
                if h != w: return r[1], "PCRE2 %s %r from %d: %s, here %s" % ("" if ok else "ILL", t, at, w, h), n, m, q
        return r[1], None, n, m, q

    with cf.ThreadPoolExecutor(PROCS) as ex: R = list(ex.map(one, enumerate(rows)))
    bad = [r for r in R if r[1]]
    print("%d patterns, %d calls against REF, %d with a match, %d of them asked of libpcre2; %d bad" % (
        len(R), sum(r[2] for r in R), sum(r[3] for r in R), sum(r[4] for r in R), len(bad)))
    for r in bad[:30]: print(r)


def L8comp(p):
    """PCRE2_UTF | PCRE2_MATCH_INVALID_UTF: libpcre2's own rule for ill-formed text, that it matches nothing"""
    C, L8 = P.C, P.L8
    e, o = C.c_int(), C.c_size_t()
    r = L8.pcre2_compile_8(p, C.c_size_t(len(p)), C.c_uint32(0x00080000 | 0x04000000), C.byref(e), C.byref(o), None)
    return C.c_void_p(r), C.c_void_p(L8.pcre2_match_data_create_from_pattern_8(C.c_void_p(r), None))


RAW = open(P.ROOT + "/docs/dev/decisions.md", "rb").read()


def price_texts(p, run, byte, n):
    raw = bytes(b if b < 128 else 32 for b in RAW[:n])
    u = P.unit(p, True, random.Random(1)) or b"foo"
    w = u.strip(b" \n") or u
    sb = {int(x, 16) for x in re.findall("..", re.sub(r"\[.*?\]", "", run.split("@")[0]))} if run != "none" else {int(byte)} if byte != "none" else {111}
    at = int(re.search(r"@(\d+)", run)[1]) if "@" in run else 0
    pos = re.findall(r"\[.*?\]|..", run.split("@")[0]) if run != "none" else []
    one = [int(pos[at], 16)] if pos and not pos[at].startswith("[") else sorted(sb)[:1]
    T = collections.OrderedDict()
    gone = bytes(32 if b in sb else b for b in raw)
    T["prose"] = raw
    T["absent"] = gone
    T["late"] = gone + b" " + u
    T["prose-late"] = raw + b" " + u
    T["every500"] = b"".join(raw[i:i + 500] + b" " + u + b" " for i in range(0, n, 500))
    T["dense"] = (u + b" ") * (n // (len(u) + 1))
    T["inside"] = (b"x" + w + b"x ") * (n // (len(w) + 3))
    T["inside-late"] = T["inside"] + b" " + u
    for b in one:
        t = bytes([b]) if b < 128 else "é".encode()
        T["scan-byte"] = t * (n // len(t))
        T["scan-byte-late"] = T["scan-byte"] + b" " + u
        T["scan-byte-500"] = b"".join(t * (500 // len(t)) + b" " + u + b" " for i in range(0, n, 500))
    T["words"] = (b"the " + u + b" of it ") * (n // (len(u) + 11))
    T["accented"] = "né é€ ".encode() * (n // 9) + b" " + u
    return T


def cmd_price(scratch, lst, out, *vers):
    ver = [v.split("=", 1) for v in vers]
    rows = [l.rstrip("\n").split("\t") for l in open(lst)]
    rows = [r for r in rows if r[2] in ("emitted", "set-leads")]
    D = tempfile.mkdtemp(prefix="pr.", dir=scratch)
    sizes = [int(x) for x in os.environ.get("SIZES", "64,1024,65536").split(",")]

    def one(ix):
        i, r = ix
        p = json.loads(r[1]).encode("latin1")
        d, fs, names = "%s/%d" % (D, i), [], []
        os.mkdir(d)
        for n in sizes:
            for k, t in price_texts(p, r[3], r[4], n).items():
                fs.append("%s/t%d" % (d, len(fs))); names.append((k, n)); open(fs[-1], "wb").write(t)
        res = {}
        for name, exe in ver:
            e = "%s/%s" % (d, name); os.mkdir(e)
            if exe.endswith(".py"):
                if subprocess.run([sys.executable, exe, r[1], e + "/rx.c"]).returncode == 3: return []
            else: subprocess.run([exe, "-p", "rx", "--features", "all", "-e", "utf8", "-o", e + "/rx.c", "--pattern", p], check=True, capture_output=True)
            subprocess.run(["nice", "gcc", "-O2", "-w", "-I" + e, P.HERE + "/price2.c", e + "/rx.c", "-o", e + "/x"], check=True)
            res[name] = [list(map(int, l.split())) for l in subprocess.run([e + "/x"] + fs, capture_output=True, text=True).stdout.splitlines()]
        return [dict(pat=r[1], why=r[2], k=r[5], src=r[0], text=k, n=n, bytes=res[ver[0][0]][j][1],
                     m={v: res[v][j][0] for v, _ in ver}, i={v: res[v][j][2] for v, _ in ver}) for j, (k, n) in enumerate(names)]

    with cf.ThreadPoolExecutor(PROCS) as ex: R = [c for x in ex.map(one, enumerate(rows)) for c in x]
    json.dump(R, open(out, "w"))
    print(len(R), "cells;", sum(len(set(c["m"].values())) > 1 for c in R), "with different match counts")


if __name__ == "__main__":
    c, *a = sys.argv[1:]
    if c == "stray": cmd_answers(*a, stray=True)
    else: {"list": cmd_list, "answers": cmd_answers, "price": cmd_price}[c](*a)
