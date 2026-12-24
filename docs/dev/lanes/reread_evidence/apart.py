#!/usr/bin/env python3
"""apart.py PCREC [--jobs J] -- compile only: over the patterns that would carry the scan memory (price.py's needs), can two scans of
the same text stay in different states for ever? `one`: no, every pair meets or ends, one state to a mark is enough.
`apart`: a pair can stay apart, so a mark needs several states (scanmem.h keeps SM_W). `large`: over 260 live states, not told."""
import collections, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import census
src = open(HERE + "/price.py").read()
ns = {"census": census, "re": re}
exec(src[src.index("def needs("):src.index("def one(a)")], ns)


def told(c):
    if not census.machines(c): return "no table"
    rows, ac, starts, cls = census.machines(c)[0]
    att, vm = "for (start = " in c, '#define RX_ENGINE "vm"' in c
    ok = lambda t: t >= 0 and (att or vm or t not in starts)
    seen = {t for q in (starts if att or vm else ac) for t in rows[q] if ok(t)}
    todo = list(seen)
    while todo:
        for t in rows[todo.pop()]:
            if ok(t) and t not in seen: seen.add(t); todo.append(t)
    if len(seen) > 260: return "large"
    live = {(p, q) for p in seen for q in seen if p < q}
    step = {}
    for p, q in live:
        step[p, q] = {(min(a, b), max(a, b)) for a, b in zip(rows[p], rows[q]) if ok(a) and ok(b) and a != b}
    back = collections.defaultdict(list)
    left = {}
    for k, v in step.items():
        v &= live; left[k] = len(v)
        for x in v: back[x].append(k)
    todo = [k for k in live if not left[k]]            # peel pairs that must meet or end: what stays can cycle apart
    n = len(live)
    while todo:
        k = todo.pop(); n -= 1
        for b in back[k]:
            left[b] -= 1
            if not left[b]: todo.append(b)
    return "apart" if n else "one"


def one(a):
    p, tag = a
    d = tempfile.mkdtemp(prefix="reread.ap.")
    r = subprocess.run(["timeout", "20", sys.argv[1], "-p", "rx", "--features", "all", "-fno-comments", "-o", d + "/r.c", "--pattern", p.encode("latin1")], capture_output=True)
    if r.returncode: return None
    c = open(d + "/r.c", encoding="latin1").read()
    if ns["needs"](c) is not True: return None
    kind = "attempt" if "for (start = " in c else "vm" if '#define RX_ENGINE "vm"' in c else "dfa"
    return tag, kind, told(c), p


if __name__ == "__main__":
    av = sys.argv
    t = collections.Counter(); ex1 = {}
    with ThreadPoolExecutor(int(av[av.index("--jobs") + 1]) if "--jobs" in av else 3) as ex:
        for r in ex.map(one, census.population(None)):
            if r: t[r[:3]] += 1; ex1.setdefault(r[:3], r[3])
    for k in sorted(t): print("%-8s %-8s %-6s %5d   e.g. %s" % (*k, t[k], ex1[k][:90]))
    print("apart: %s (%d patterns)" % ("OK" if t else "FAIL", sum(t.values())))
    sys.exit(0 if t else 1)
