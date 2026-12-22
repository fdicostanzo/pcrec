#!/usr/bin/env python3
"""fold_dup_diff.py PCREC KEPT N [SEED] -- generated alternations in which a FOLD makes a branch equal to an earlier one and
what lies between refuses the move (review r297 F2; src/opt/altnf.c DUPLICATES). Lane eqclassfix, 2026-12-22.

For each of N lists: the matcher of PCREC, and the one with the merge off (-fno-altcls-merge), against libpcre2 10.46 on
every string over `abcd` up to 5 letters: span and every capture. KEPT is a compiler that keeps such a branch (sabotage
S4983 applied); a list whose C differs between the two is MOVED by the rule. Where libpcre2's own auto-possessification
loses a match before an atomic group that can be empty (docs/dev/upstream_issues.md U30), its answer without that
optimization is the reference; the lists concerned are counted. Prints the counts, by what lies between.
PCREC and KEPT are pcrec-harness binaries. Works in a fresh directory under TMPDIR. Exit 1 on a wrong answer."""
import concurrent.futures as cf, ctypes, itertools, os, random, subprocess, sys, tempfile
L = ctypes.CDLL("/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0")
P, Z = ctypes.c_void_p, ctypes.c_size_t
L.pcre2_compile_8.restype = P
L.pcre2_compile_8.argtypes = [ctypes.c_char_p, Z, ctypes.c_uint32, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Z), P]
L.pcre2_match_data_create_from_pattern_8.restype = P
L.pcre2_match_data_create_from_pattern_8.argtypes = [P, P]
L.pcre2_match_8.argtypes = [P, ctypes.c_char_p, Z, Z, ctypes.c_uint32, P, P]
L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(Z)
L.pcre2_get_ovector_pointer_8.argtypes = [P]
UNSET = (1 << 64) - 1
SUBJ = ["".join(t).encode() for n in range(6) for t in itertools.product("abcd", repeat=n)]
DRV = """#include <stdio.h>
#include "x.c"
int main(void) { static unsigned char b[64]; unsigned n;
    while (fread(&n, 4, 1, stdin) == 1) {
        ptrdiff_t c[RX_NCAPS][2]; if (n && fread(b, 1, n, stdin) != n) return 3;
        for (int i = 0; i < RX_NCAPS; i++) c[i][0] = c[i][1] = -1;
        int r = rx_search(b, n, 0, c);
        if (r != 1) { printf("%d\\n", r); continue; }
        for (int i = 0; i < RX_NCAPS; i++) printf("%td,%td ", c[i][0], c[i][1]);
        printf("\\n"); }
    return 0; }
"""
BETWEEN = {   # u: a letter the branches start with, or can; s: the set of the folded position
    "repeat": ["%(u)s*", "[%(u)s%(s)s]*", "(?>%(u)s*)", "%(u)s{1,3}"],
    "keep": [r"%(u)s\K.?", r"\K%(u)s*", r"%(u)s*\K"],
    "capture": ["(%(u)s)*", "(%(u)s)?.?", "(%(u)s*)(.)?", r"(%(u)s)\2?"],
    "call": ["(?1)*", "(?1)?%(u)s*", "%(u)s?(?1)?"],
    "look": ["(?=(%(u)s))%(u)s*", "(?=%(u)s)", "(?!%(u)sb)%(u)s*", "(?<=%(u)s)a?"],
    "short": ["%(u)s?", "", "%(u)s"],
}
HEAD = ["(b?c|a)?", "(a|(?:bc?))??", "(d|)"]
TAIL = ["", "$", "(?=.?$)", "[ab]", r"\1$", "(?:c|$)", "d?$", r"(?<!\1)$"]
SHAPE = ["%(h)s(?:%(l)s)%(t)s", "%(h)s(?:%(l)s)%(t)s", "%(h)s(?:%(l)s)+%(t)s", "%(h)s(?>%(l)s)%(t)s", "%(h)s(?=%(l)s)..?%(t)s", "%(h)s(?:(?:%(l)s)c)?%(t)s"]

def pattern(rng):
    kind = rng.choice(sorted(BETWEEN))
    u = [rng.choice("abcd") for _ in range(rng.randint(1, 2))]
    at = rng.randint(0, len(u))
    s = rng.sample("abcd", rng.choice([2, 2, 3]))
    br = lambda x: "".join(u[:at]) + (x[0] if len(x) == 1 else "[" + "".join(sorted(x)) + "]") + "".join(u[at:])
    c = rng.randint(1, len(s) - 1)
    first = u[0] if at else s[0]
    b = [br(s[:c]), br(s[c:])]
    b += [rng.choice(BETWEEN[kind]) % {"u": first, "s": "".join(s)}]
    b += [br(s)] if len(s) == 2 or rng.random() < .5 else [br([s[0], s[2]]), br([s[1]])]
    for _ in range(rng.choice([0, 0, 0, 1, 2])):
        b.insert(rng.randint(0, len(b)), "".join(rng.choice("abcd") for _ in range(rng.randint(1, 4))))
    return kind, rng.choice(SHAPE) % {"h": rng.choice(HEAD), "l": "|".join(b), "t": rng.choice(TAIL)}

NO_AUTO_POSSESS = 0x4000

def oracle(pat, opt):
    e, o = ctypes.c_int(), Z()
    p = pat.encode()
    code = L.pcre2_compile_8(p, len(p), opt, ctypes.byref(e), ctypes.byref(o), None)
    if not code: return None
    md = L.pcre2_match_data_create_from_pattern_8(code, None)
    n = 1 + pat.replace("(?", "").replace("\\(", "").count("(")
    out = []
    for s in SUBJ:
        r = L.pcre2_match_8(code, s, len(s), 0, 0, md, None)
        if r == -1: out.append("0"); continue
        assert r > 0, (pat, s, r)
        v = L.pcre2_get_ovector_pointer_8(md)
        out.append(" ".join("%d,%d" % ((v[2 * i], v[2 * i + 1]) if i < r and v[2 * i] != UNSET else (-1, -1)) for i in range(n)) + " ")
    return out

INPUT = b"".join(len(s).to_bytes(4, "little") + s for s in SUBJ)

def emit(binary, pat, args, d):
    os.makedirs(d)
    r = subprocess.run([binary, "--features", "all", *args, "-p", "rx", "-o", "x.c", "--pattern", pat], cwd=d, capture_output=True)
    return None if r.returncode else open(d + "/x.c").read()

def answers(d):
    open(d + "/m.c", "w").write(DRV)
    subprocess.run(["gcc", "-O1", "-w", "-o", "m", "m.c"], cwd=d, check=True)
    return subprocess.run(["./m"], input=INPUT, cwd=d, capture_output=True, timeout=60).stdout.decode().split("\n")[:-1]

def one(job):
    i, kind, pat = job
    d = "%s/%d" % (D, i)
    eng = ["--engine=vm"] if i % 2 else []
    want, plain = oracle(pat, 0), oracle(pat, NO_AUTO_POSSESS)
    u30 = want != plain and "(?>" in pat
    if u30: want = plain
    new, kept = emit(PCREC, pat, eng, d + "/new"), emit(KEPT, pat, eng, d + "/kept")
    if want is None or new is None: return kind, pat, "refused", None, None, False
    off = emit(PCREC, pat, eng + ["-fno-altcls-merge"], d + "/off")
    wrong = [(w, SUBJ[k], a, b) for w in ("new",) + (("off",) if off else ())
             for k, (a, b) in enumerate(itertools.zip_longest(answers(d + "/" + w), want)) if a != b]
    return kind, pat, "ok", new != kept, wrong, u30

PCREC, KEPT, N = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), int(sys.argv[3])
D = tempfile.mkdtemp(prefix="fold_dup.")
rng, seen, jobs = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 297), set(), []
while len(jobs) < N:
    k, p = pattern(rng)
    if p not in seen: seen.add(p); jobs.append((len(jobs), k, p))
with cf.ThreadPoolExecutor(int(os.environ.get("PROCS", "2"))) as ex: R = list(ex.map(one, jobs))
bad = [r for r in R if r[4]]
for k in sorted(BETWEEN):
    q = [r for r in R if r[0] == k]
    print("%-8s lists %4d  refused %3d  moved %4d  wrong %d" % (k, len(q), sum(r[2] == "refused" for r in q), sum(bool(r[3]) for r in q), sum(bool(r[4]) for r in q)))
print("COMPLETE: %d lists, %d refused, %d compared with libpcre2 on %d subjects each, merge on and off; %d moved by the rule, %d judged without auto-possess (U30), %d wrong"
      % (len(R), sum(r[2] == "refused" for r in R), sum(r[2] == "ok" for r in R), len(SUBJ), sum(bool(r[3]) for r in R), sum(r[5] for r in R), len(bad)))
for r in bad[:10]: print("WRONG", r[0], r[1], r[4][:3])
sys.exit(bool(bad))
