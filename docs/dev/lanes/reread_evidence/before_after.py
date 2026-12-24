#!/usr/bin/env python3
"""before_after.py PCREC CENSUS.tsv [--kinds call,loop] [--max N] [--fuzz N] -- for each row the census flagged: the same pattern and text
through the prototype memory (scanmem.h): instructions before and after at 16 and 64 KiB, answers compared on that text
and on random ones, and libpcre2's own growth on it. Prints a TSV and a verdict (FAIL on any different answer)."""
import collections, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "tests", "lib"))
import pcrec_tmproot  # noqa: F401


def sh(a, t=120):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=t, errors="replace")
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 124, "", "")


def pc(pat, u, s):
    r = sh([P2, pat.encode("latin1").hex(), u, s, "2048", "8192"], 40)
    v = [re.sub(r"\(.*?\)", "", x) for x in r.stdout.replace("|", " ").split()]
    def g(i):
        try: return "x%.1f" % (int(v[4 + i]) / max(1, int(v[i])))
        except (ValueError, IndexError): return "?"
    return g(0), g(2)       # find-all growth for 4 times the text: interpreter, JIT


def row(a):
    kind, stamp, u, s, pat = a
    d = tempfile.mkdtemp(prefix="reread.ba.")
    r = sh(["bash", HERE + "/mkcmp.sh", d, PCREC, pat])
    p = pc(pat, u, s)
    if r.returncode: return [kind, stamp, "-", "-", "-", *p, (r.stdout.strip().splitlines() or ["?"])[-1][:60], pat]
    f = sh([d + "/cmp", "find", "-", u, s, "16384", "65536"])
    m = re.findall(r"before (\d+) after (\d+)( DIFFERENT)?", f.stdout)
    if len(m) != 2: return [kind, stamp, "-", "-", "-", *p, "stopped", pat]
    alpha = "".join(sorted(set(re.findall("..", (u + s).replace("-", ""))) | {"0a", "61"}))
    z = sh([d + "/cmp", "fuzz", alpha, str(FUZZ), "7"])
    bad = "DIFFERENT" in f.stdout or z.returncode == 1
    b = [int(x[0]) for x in m]; c = [int(x[1]) for x in m]
    g = c[1] / c[0]                                  # a give-up at the step budget grows slowly too: so also a bound per byte
    v = "DIFFERENT" if bad else "cured" if g < 6 and c[1] < 20000 * 65536 else "less" if c[1] < b[1] * .5 else "not cured"
    return [kind, stamp, str(b[1]), str(c[1]), "x%.1f to x%.1f" % (b[1] / b[0], g), *p, v, pat]


av = sys.argv[1:]
opt = lambda k, d: av[av.index(k) + 1] if k in av else d
PCREC, FUZZ = av[0], int(opt("--fuzz", "400"))
P2 = tempfile.mkdtemp(prefix="reread.p2.") + "/p2grow"
subprocess.run(["gcc", "-O2", "-w", HERE + "/p2grow.c", "-o", P2, "-lpcre2-8"], check=True)
kinds = opt("--kinds", "call,loop").split(",")
rows = []
for l in open(av[1], encoding="latin1"):
    f = l.rstrip("\n").split("\t")
    if f[1] in kinds: rows.append((f[1], f[2], f[8], f[9], f[11]))
rows = rows[:int(opt("--max", "99999"))]
t = collections.Counter()
with ThreadPoolExecutor(int(opt("--jobs", "2"))) as ex:
    for r in ex.map(row, rows):
        print("\t".join(r), flush=True); t[r[7]] += 1
for k, n in t.most_common(): print("#", n, k)
bad = t["DIFFERENT"]
print("before_after: %s (%d rows, %d with a different answer)" % ("FAIL" if bad or not rows else "OK", len(rows), bad))
sys.exit(1 if bad or not rows else 0)
