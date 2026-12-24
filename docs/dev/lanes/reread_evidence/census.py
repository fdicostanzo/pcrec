#!/usr/bin/env python3
"""census.py -- which patterns' searches read more than linearly, by counted loads.

  census.py PCREC OUT.tsv [--jobs J] [--only wild|corpus|witness] [--shard I/N] [--skip N] [--pat P]...

For each pattern: compile with default options, build the load-counting artifact, make texts from the pattern's
OWN machine (the emitted tables: words that return a state to itself without accepting, with a word that leads
from a start state there), from sample matches of the pattern and from random words over its byte classes; count at
1,024 and 4,096 bytes; confirm the worst text at 4,096 and 16,384. `call`: one search is quadratic. `loop`: only
the find-all is. `runaway`: four texts passed the caps already at 1 KiB (backtracking). A clean row means none of these texts is bad, not a proof."""
import collections, os, random, re, shutil, subprocess, sys, tempfile, warnings
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore")
import re._parser as sp
import re._constants as sc
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tests", "lib"))
import pcrec_tmproot  # noqa: F401  (tempfile under the pcrec temp root)
BENCH = "/home/pcrec/projects/pcrec-bench/bench/"
WILD = ["capability/patterns.rxt", "loglines/export/loglines.rxt", "email/export/email.rxt"]
WITNESS = [r"(?<=key=)[a-z]+[^#]*d(?:$|^)", r"(?m)^a[^q]*q$", r"a(?:(?>b|bc)d[^q]*)?", r"(?>a|ab)*c",
           r"a(?:[^q]*q)?", r"foo(?=.*bar)"]
CC = ["gcc", "-O0", "-w", "-fno-pie", "-fsanitize=kernel-address", "--param", "asan-instrumentation-with-call-threshold=0",
      "--param", "asan-stack=0", "--param", "asan-globals=0", "-fno-builtin-memchr", "-fno-builtin-memrchr",
      "-fno-builtin-memcmp", "-fno-builtin-memmem", "-fcf-protection=none"]
STAMPS = ["ENGINE", "DFA_SCAN", "VM_PREFILTER", "DFA_START", "VM_START_SCAN", "REQ_WHY"]


def rxt(path):
    with open(path, encoding="latin1") as f:
        return [l[8:].rstrip("\n") for l in f if l.startswith("pattern ")]


def population(only):
    wild = [p for f in WILD for p in rxt(BENCH + f)]
    corpus = [p for d, _, fs in sorted(os.walk(ROOT + "/tests")) for f in sorted(fs) if f.endswith(".rxt") for p in rxt(os.path.join(d, f))]
    out = collections.OrderedDict()
    for tag, ps in (("witness", WITNESS), ("wild", wild), ("corpus", corpus)):
        if only and tag != only: continue
        for p in ps: out.setdefault(p, tag)
    return list(out.items())


def ints(s): return [int(x) for x in re.findall(r"-?\d+", s)]


def machines(c, pres=("rx_forward", "rx_retry")):
    """[(next rows with -1 dead, accepting set, start states, class -> bytes)] of the emitted scans."""
    arr = {m[1]: ints(m[2]) for m in re.finditer(r"static const (?:unsigned |signed )?\w+ (\w+)\[\d+\] = \{([^{}&]*)\};", c)}
    out = []
    for pre in pres:
        cls, nx, acc = (arr.get(pre + s) for s in ("_byte_class", "_next_state", "_is_accepting"))
        if not cls or not nx: continue
        nc = max(cls) + 1
        ns = len(nx) // nc
        if len(nx) % nc or not ns: continue
        dead = max(nx) if max(nx) in (255, 65535) else -1
        scale = nc if any(v >= ns for v in nx if v not in (dead, -1)) else 1
        rows = [[(-1 if v in (dead, -1) or v // scale >= ns else v // scale) for v in nx[i * nc:(i + 1) * nc]] for i in range(ns)]
        if acc and len(acc) == ns: ac = {i for i in range(ns) if acc[i]}
        elif acc and scale > 1: ac = {i for i in range(ns) if i * nc < len(acc) and acc[i * nc]}
        else: ac = set()
        starts = {0} | {v // scale for k, a in arr.items() if k.startswith(pre) and "seed" in k for v in a if 0 <= v // scale < ns}
        out.append((rows, ac, sorted(starts), cls))
    t = re.findall(r"\*const rx_targets_(\d+)\[\d+\] = \{([^}]*)\}", c)
    if t and "rx_byte_class" in arr:
        lab = lambda s: [int(m[1]) if m[1] else -1 for m in re.finditer(r"&&rx_(?:s(\d+)|dead)", s)]
        rows = [lab(b) for _, b in t]
        seeds = {x for m in re.finditer(r"rx_\w*seed_state\[\d+\] = \{([^}]*)\}", c) for x in lab(m[1]) if x >= 0}
        seeds |= {int(x) for x in re.findall(r"goto rx_s(\d+)", c)[:4]} | {int(x) for x in re.findall(r"&&rx_s(\d+)\s*[:;]", c)}
        out.append((rows, set(), sorted(seeds | {0}), arr["rx_byte_class"]))
    return out


def loop_words(m, rng):
    """Words w with start -w-> q and q -w-> q, q's loop meeting no accepting state."""
    rows, ac, starts, cls = m
    if len(rows) > 400: return []
    rep = {}
    for b in list(range(97, 123)) + list(range(32, 127)) + list(range(256)): rep.setdefault(cls[b], b)
    cl = [k for k in range(len(rows[0])) if k in rep]
    qs = [q for q in range(len(rows)) if q not in ac and any(t >= 0 for t in rows[q])]
    rng.shuffle(qs)
    out = []
    for q in qs[:24]:
        for s in starts[:4]:
            seen, todo, budget = {(s, q): None}, collections.deque([(s, q)]), 3000
            while todo and budget:
                budget -= 1
                cur = todo.popleft()
                hit = None
                for k in cl:
                    nxt = rows[cur[0]][k], rows[cur[1]][k]
                    if nxt[0] < 0 or nxt[1] < 0 or nxt[1] in ac: continue
                    if nxt == (q, q): hit = k; break
                    if nxt not in seen: seen[nxt] = (cur, k); todo.append(nxt)
                if hit is not None:
                    w = [rep[hit]]
                    while seen[cur]: cur, k = seen[cur]; w.append(rep[k])
                    out.append(bytes(w[::-1])); break
    return out


def gen(t, rng, depth=0):
    """One sample text of a parsed pattern (lookarounds and conditions are ignored)."""
    o = b""
    for op, av in t:
        if op is sc.LITERAL: o += bytes([av & 255])
        elif op is sc.NOT_LITERAL: o += rng.choice([x for x in (b"a", b"z", b"-", b"0") if x[0] != av])
        elif op is sc.ANY: o += rng.choice([b"x", b"0", b" "])
        elif op is sc.IN: o += one(av, rng)
        elif op is sc.BRANCH: o += gen(rng.choice(av[1]), rng, depth + 1)
        elif op is sc.SUBPATTERN: o += gen(av[3], rng, depth + 1)
        elif op is sc.ATOMIC_GROUP: o += gen(av, rng, depth + 1)
        elif op in (sc.MAX_REPEAT, sc.MIN_REPEAT, sc.POSSESSIVE_REPEAT):
            a, b, s = av
            for _ in range(min(int(a) + (rng.randrange(3) if b > a else 0), int(b), 12)): o += gen(s, rng, depth + 1)
        elif op is sc.ASSERT and depth < 6 and av[0] < 0: o += gen(av[1], rng, depth + 1)
    return o[:400]


def one(av, rng):
    neg = av[0][0] is sc.NEGATE
    cat = {sc.CATEGORY_DIGIT: "0123456789", sc.CATEGORY_SPACE: " \t\n", sc.CATEGORY_WORD: "abz09_"}
    s = set()
    for op, a in av:
        if op is sc.LITERAL: s.add(a & 255)
        elif op is sc.RANGE: s |= {min(a[0], 255), min(a[1], 255), min((a[0] + a[1]) // 2, 255)} if not neg else set(range(min(a[0], 255), min(a[1], 255) + 1))
        elif op is sc.CATEGORY: s |= set(map(ord, cat.get(a, "a -")))
    if neg: s = {x for x in b"abkqxz019 \n-,;=#\"'<>/." if x not in s} or {0}
    return bytes([rng.choice(sorted(s))])


def texts(pat, c, rng):
    ms = machines(c)
    lw = [w for m in ms for w in loop_words(m, rng)]
    samp = []
    try:
        t = sp.parse(pat)
        samp = [gen(t, rng) for _ in range(8)]
    except Exception: pass
    alpha = []
    for m in ms:
        seen = set()
        for b in list(b"abcdefghijklmnopqrstuvwxyz0123456789 \n") + list(range(33, 256)):
            if m[3][b] not in seen: seen.add(m[3][b]); alpha.append(b)
    alpha += [b for b in re.sub(r"\\.|[\[\](){}?*+|^$.:<>=!]", "", pat).encode("latin1", "replace")][:20]
    alpha = list(dict.fromkeys(alpha + list(b"a \n")))[:40]
    units = list(dict.fromkeys(sorted(lw, key=len)))[:20]
    samp = [s for s in dict.fromkeys(samp) if s]
    for s in samp[:5]:
        units += [s, s + b"\n", s + b" ", s[:-1], s[:len(s) // 2 + 1]]
    units += [bytes(rng.choice(alpha) for _ in range(rng.randint(1, 5))) for _ in range(20)]
    units = [u for u in dict.fromkeys(units) if 0 < len(u) <= 200]
    every = bytes(alpha)
    sufs = list(dict.fromkeys([b"", samp[0] if samp else every, every] + ([samp[-1] + bytes([rng.choice(alpha)])] if samp else [])))
    return [(b"", u, s) for u in units for s in sufs], len(lw), bool(ms)


hx = lambda b: b.hex() or "-"


def count(exe, ts, n1, n2, cap, ms):
    try:
        r = subprocess.run([exe, str(n1), str(n2), str(cap), str(ms)], input="".join("%s %s %s\n" % tuple(map(hx, t)) for t in ts),
                           capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired: return []
    return [tuple(map(int, l.split())) for l in r.stdout.splitlines()]


def grow(a, b, n2): return b >= 9 * max(a, 1) and b > 12 * n2


def one_pattern(a):
    pcrec, drv, pat, tag, extra = a
    d = tempfile.mkdtemp(prefix="reread.")
    try:
        r = subprocess.run(["timeout", "20", pcrec, "-p", "rx", "--features", "all", "-fno-comments", *extra, "-o", d + "/rx.c", "--pattern", pat.encode("latin1")], capture_output=True)
        if r.returncode: return [tag, "refused"]
        c = open(d + "/rx.c", encoding="latin1").read()
        st = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c))
        s = "/".join(st.get(k, "-") for k in STAMPS)
        g = subprocess.run(["timeout", "60", *CC, "-I" + d, "-o", d + "/x", "-no-pie", d + "/rx.c", drv], capture_output=True)
        if g.returncode: return [tag, "nobuild", s]
        rng = random.Random(pat)
        ts, nlw, mach = texts(pat, c, rng)
        res = count(d + "/x", ts, 1024, 4096, 40_000_000, 150)
        best = {}
        for t, x in zip(ts, res):
            for kind, i in (("call", 2), ("loop", 0)):
                for w in (i, i + 4):                      # loads, then instructions
                    if grow(x[w], x[w + 1], 4096 * (1 if w < 4 else 40)) and (w < 4, x[w + 1]) > best.get(kind, ((False, 0),))[0]: best[kind] = ((w < 4, x[w + 1]), t, w)
        for kind in ("call", "loop"):
            if kind not in best: continue
            _, t, w = best[kind]
            y = count(d + "/x", [t], 4096, 16384, 600_000_000, 6000)
            if y and (y[0][w + 1] >= 11 * max(1, y[0][w]) or y[0][9] == -99):
                return [tag, kind, s, "loads" if w < 4 else "instr", str(y[0][w]), str(y[0][w + 1]), str(y[0][8]), str(y[0][9]), hx(t[1]), hx(t[2]), "lw%d" % nlw]
        return [tag, "clean" if len(res) == len(ts) else "runaway" if sum(x[9] == -99 for x in res) >= 4 else "died", s, "mach" if mach else "nomach", str(len(ts)), "", "", "", "", "", "lw%d" % nlw]
    except Exception as e:
        return [tag, "error", repr(e)[:80]]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main():
    av = sys.argv[1:]
    def opt(k, dflt=None): return av[av.index(k) + 1] if k in av else dflt
    pats = [av[i + 1] for i, x in enumerate(av) if x == "--pat"]
    extra = [av[i + 1] for i, x in enumerate(av) if x == "--flag"]
    pop = [(p, "arg") for p in pats] or population(opt("--only"))
    i, n = map(int, opt("--shard", "0/1").split("/"))
    pop = pop[int(opt("--skip", "0")):][i::n]
    drv = tempfile.mkdtemp(prefix="reread.drv.") + "/drv.o"
    subprocess.run(["gcc", "-O2", "-w", "-fno-builtin", "-c", HERE + "/grow_drv.c", "-o", drv], check=True)
    tally = collections.Counter()
    with ThreadPoolExecutor(int(opt("--jobs", "3"))) as ex, open(av[1], "w", encoding="latin1") as f:
        for (p, _), r in zip(pop, ex.map(one_pattern, [(av[0], drv, p, t, extra) for p, t in pop])):
            f.write("\t".join(r + [""] * (11 - len(r)) + [p]) + "\n"); f.flush()
            tally[(r[0], r[1])] += 1
    for k in sorted(tally): print(*k, tally[k])
    ran = sum(v for k, v in tally.items() if k[1] in ("clean", "call", "loop", "runaway"))
    if opt("--only") == "witness":
        bad = tally[("witness", "clean")]
        print("census: %s (%d witnesses, %d read as clean)" % ("OK" if not bad and ran == len(WITNESS) else "FAIL", ran, bad))
        return 0 if not bad and ran == len(WITNESS) else 1
    print("census: OK (%d of %d patterns counted)" % (ran, len(pop)) if ran else "census: FAIL (nothing counted)")
    return 0 if ran else 1


if __name__ == "__main__": sys.exit(main())
