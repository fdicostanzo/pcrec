#!/usr/bin/env python3
"""price.py PCREC [--only wild|corpus] [--every K] [--jobs J] -- what the scan memory costs where nothing is wrong.
Every pattern the patch takes: instructions of a find-all over two ordinary texts (256 KiB of this repository's specification;
as much of made log lines) before and after, object size, all spans compared on them and on 300 random texts.
`needs` (its own comment has the rule): the artifact can re-read without end; the others are told at compile time and would
carry nothing. FAIL on a different answer."""
import collections, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import census


def sh(a, t=120):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=t, errors="replace")
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 124, "", "")


def needs(c):
    """True: the artifact can re-read without end. A find-all: a loop of steps that record no accept lies past an accept. The
    attempt scan: such a loop lies past its start. A VM's pre-scan, asked again after a failed attempt: any loop at all, but
    for the start state's own where a start search skips it, or a loop in the reverse machine (a candidate of any length).
    None: no table to tell from."""
    vm, att = '#define RX_ENGINE "vm"' in c, "for (start = " in c
    skip = '#define RX_DFA_START "none"' not in c
    bc = re.search(r"rx_forward_is_accepting_by_class\[\d+\] = \{([^}]*)\}", c)
    bc = census.ints(bc[1]) if bc else None
    ms = census.machines(c)
    rev = census.machines(c, ("rx_reverse",))[:1] if "rx_reverse_next_state[" in c else []
    if vm and not att and rev:
        live = set(range(len(rev[0][0])))
        while True:
            cut = {q for q in live if not any(t in live for t in rev[0][0][q])}
            if not cut: break
            live -= cut
        if live: return True
    for rows, ac, starts, cls in ms[:1]:
        nc = len(rows[0])
        acc = lambda q, k: bool(bc[q * nc + k]) if bc and len(bc) == len(rows) * nc else q in ac
        reask = vm and not att
        def ok(q, t): return t >= 0 and (att or (not (q in starts and t in starts and skip) if reask else t not in starts))
        nx = lambda q, plain: {t for k, t in enumerate(rows[q]) if ok(q, t) and not (plain and not reask and acc(q, k))}
        seen = set(starts) if vm or att else {t for q in range(len(rows)) for k, t in enumerate(rows[q]) if t >= 0 and acc(q, k)}
        todo = list(seen)
        while todo:
            for t in nx(todo.pop(), False):
                if t not in seen: seen.add(t); todo.append(t)
        live = set(seen)
        while True:                                  # peel states with no such step left inside: what stays holds a loop
            cut = {q for q in live if not nx(q, True) & live}
            if not cut: return bool(live)
            live -= cut
    return None


def one(a):
    p, tag = a
    d = tempfile.mkdtemp(prefix="reread.pr.")
    r = sh(["bash", HERE + "/mkcmp.sh", d, PCREC, p])
    if r.returncode: return (r.stdout.strip().split("\n")[-1],)
    c = open(d + "/rx.c", encoding="latin1").read()
    st = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c))
    v, bad = [], False
    for f in TEXTS:
        t = sh([d + "/cmp", "file", f], 20)
        m = re.search(r"before (\d+) after (\d+)", t.stdout)
        v += [int(m[1]), int(m[2])] if m else [0, 0]
        bad |= t.returncode == 1
    al = "".join("%02x" % x for x in dict.fromkeys(list(re.sub(r"\\.|[\[\](){}?*+|^$.]", "", p).encode("latin1", "replace")[:14]) + list(b"a \n")))
    bad |= sh([d + "/cmp", "fuzz", al, "300", "3"], 60).returncode == 1
    return ("DIFFERENT" if bad else "same", tag, st.get("ENGINE", "") + "/" + st.get("DFA_SCAN", "-"), str(needs(c)), open(d + "/size").read().strip(), *map(str, v), p)


av = sys.argv[1:]
opt = lambda k, d: av[av.index(k) + 1] if k in av else d
PCREC = av[0]
D = tempfile.mkdtemp(prefix="reread.txt.")
TEXTS = [D + "/spec", D + "/log"]
open(TEXTS[0], "wb").write(b"".join(open(os.path.join(census.ROOT, "docs/spec", x), "rb").read() for x in ("tuning.md", "match_api.md", "limits.md"))[:262144])
g = random.Random(1)
with open(TEXTS[1], "w") as f:
    n = 0
    while n < 262144:
        l = '10.%d.0.%d - - [23/Dec/2026:%02d:%02d:07 +0000] "GET /a/%x?id=%d HTTP/1.1" %d %d "user=%s; key=%x" %s timed out\n' % (
            g.randrange(256), g.randrange(256), g.randrange(24), g.randrange(60), g.getrandbits(40), g.randrange(9999), g.choice([200, 404, 500]), g.randrange(99999),
            g.choice(["ann", "bob", "eve"]), g.getrandbits(32), g.choice(["INFO", "ERROR", "WARN"]))
        f.write(l); n += len(l)
pop = census.population(opt("--only", None))[::int(opt("--every", "1"))]
t, rows = collections.Counter(), []
with ThreadPoolExecutor(int(opt("--jobs", "3"))) as ex:
    for r in ex.map(one, pop):
        t[r[0]] += 1
        if len(r) > 1: rows.append(r); print("\t".join(r), flush=True)
def stat(v): v = sorted(v); return "median %.3f, 95th %.3f, worst %.3f" % (v[len(v) // 2], v[len(v) * 95 // 100], v[-1]) if v else "none"
for want in ("True", "False", "None"):
    for kind in ("dfa/unanchored", "dfa/attempt", "vm"):
        s = [r for r in rows if r[3] == want and r[2].startswith(kind)]
        if s: print("# needs=%s %s: %d patterns; instructions after/before %s" % (want, kind, len(s), stat([int(r[k + 1]) / int(r[k]) for r in s for k in (5, 7) if int(r[k]) > 100000])))
sz = [int(r[4].split()[1]) - int(r[4].split()[0]) for r in rows]
print("# object bytes added: median %d, largest %d" % (sorted(sz)[len(sz) // 2], max(sz)) if sz else "#")
for k, n in t.most_common(): print("#", n, k)
bad = t["DIFFERENT"]
print("price: %s (%d compared, %d different)" % ("FAIL" if bad or not rows else "OK", len(rows), bad))
sys.exit(1 if bad or not rows else 0)
