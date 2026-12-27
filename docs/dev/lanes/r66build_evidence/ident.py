#!/usr/bin/env python3
"""r66build: BASE vs TIP (and BASE vs TIP+deny) over the corpus argv streams
(c-default, c-vm) and the composition stream, at the given levels and bases.
Every changed line of every mover is classified: the only allowed change is a
pf_memchr_use line `const void *q = memchr(S + L, B, N[ - 1] - L);` turned
into the same line with exactly the own-byte test in front (`S[L] == B ? S +
L : `, or `L < N && ` first where the store two lines below adds 1, the back
row). The census of each moved site's enclosing lexical blocks is recorded.

Usage: ident.py BASEBIN TIPBIN TREE OUT [--tip-extra ARG]... [--levels L,..]
                [--bases byte,utf8] [--jobs N] [--no-comp]
"""
import argparse, difflib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("tip"); ap.add_argument("tree"); ap.add_argument("out")
ap.add_argument("--tip-extra", action="append", default=[])
ap.add_argument("--levels", default="none,x86-64-v3,x86-64,armv8-a")
ap.add_argument("--bases", default="byte,utf8")
ap.add_argument("--jobs", type=int, default=6)
ap.add_argument("--no-comp", action="store_true")
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.tree, "scripts"))
import emit_sweep as es

PF = re.compile(r'^(\s*)const void \*q = memchr\((\w+) \+ (\w+), (\d+), (\w+)( - 1)? - (\w+)\);$')

def expected(old, after):
    m = PF.match(old)
    if not m or m.group(3) != m.group(7): return None, None
    ind, s, lo, b, n = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    back = bool(re.search(r'\+ 1;$', after.strip()))
    pre = (f"{lo} < {n} && " if back else "") + f"{s}[{lo}] == {b} ? {s} + {lo} : "
    return old.replace("const void *q = ", "const void *q = " + pre, 1), ("back" if back else ("bounded" if m.group(6) else "unbounded"))

def openers(lines, i):
    depth, out = 0, []
    for j in range(i - 1, -1, -1):
        l = lines[j]
        t = re.sub(r'"(\\.|[^"\\])*"', '""', l); t = re.sub(r"'(\\.|[^'\\])*'", "''", t); t = re.sub(r'//.*', '', t)
        for ch in reversed(t):
            if ch == '}': depth += 1
            elif ch == '{':
                if depth == 0: out.append(l.strip()[:100])
                else: depth -= 1
        if re.match(r'^(static|int|size_t|ptrdiff_t)\b.*\(', l) and not l.startswith(' '): out.append("FN:" + l.strip()[:100]); break
    return out

def classify(ta, tb):
    """([(kind, ok, old, new, openers)], unexplained lines) for one artifact pair."""
    la, lb = ta.decode("latin-1").split("\n"), tb.decode("latin-1").split("\n")
    sm = difflib.SequenceMatcher(None, la, lb, autojunk=False)
    sites, bad = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal": continue
        if op == "replace" and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                old, new = la[i1 + k], lb[j1 + k]
                after = la[i1 + k + 2] if i1 + k + 2 < len(la) else ""
                exp, kind = expected(old, after)
                if exp is not None and exp == new:
                    sites.append((kind, old.strip(), new.strip(), openers(lb, j1 + k)))
                else:
                    bad.append((old, new))
        else:
            bad.append(("\n".join(la[i1:i2]), "\n".join(lb[j1:j2])))
    return sites, bad

def comp(binp, pat, base, eng, lvl, extra):
    argv = [binp, "-p", "rx", "--features", "all"]
    if base == "utf8": argv += ["-e", "utf8"]
    if eng == "vm": argv.append("--engine=vm")
    if lvl != "none": argv.append("-fmemfn-simd=" + lvl)
    argv += list(extra) + ["-o", "-", "--pattern", pat]
    try:
        r = subprocess.run(argv, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "timeout", b""
    return r.returncode, r.stdout

def comp_file(binp, f, lvl, extra, d):
    argv = [binp, "--features", "all"] + (["-fmemfn-simd=" + lvl] if lvl != "none" else []) + list(extra) + [f, "-o", d]
    try:
        r = subprocess.run(argv, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        return "timeout", {}
    arts = {}
    for fn in sorted(os.listdir(d)):
        with open(os.path.join(d, fn), "rb") as fh: arts[fn] = fh.read()
    return r.returncode, arts

pats = es.distinct_patterns(es.enumerate_corpus(a.base, a.tree, 60))
pats = [p.encode("latin-1") if isinstance(p, str) else p for p in pats]
if os.environ.get("LIMIT"): pats = pats[::max(1, len(pats) // int(os.environ["LIMIT"]))]
levels = a.levels.split(","); bases = a.bases.split(",")
cells = [(b, e, l) for l in levels for b in bases for e in ("default", "vm")]
os.makedirs(a.out, exist_ok=True)

def task(item):
    pat, (b, e, l) = item
    ra, oa = comp(a.base, pat, b, e, l, [])
    rb, ob = comp(a.tip, pat, b, e, l, a.tip_extra)
    if ra != rb: return pat, (b, e, l), "asym", [], [(str(ra), str(rb))]
    if oa == ob: return pat, (b, e, l), "same", [], []
    s, bad = classify(oa, ob)
    return pat, (b, e, l), "moved", s, bad

res = {}
with ThreadPoolExecutor(a.jobs) as ex:
    for pat, cell, st, sites, bad in ex.map(task, [(p, c) for c in cells for p in pats]):
        res.setdefault("|".join(cell), []).append({"pattern": pat.decode("latin-1"), "status": st, "sites": sites, "bad": bad})

if not a.no_comp:
    files = es.find_files(a.tree, (".rxt", ".rxtin"))
    if os.environ.get("LIMIT"): files = files[::max(1, len(files) // int(os.environ["LIMIT"]))]
    def ctask(item):
        f, l = item
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
            da, db = os.path.join(t, "a"), os.path.join(t, "b"); os.makedirs(da); os.makedirs(db)
            ra, aa = comp_file(a.base, f, l, [], da)
            rb, ab = comp_file(a.tip, f, l, a.tip_extra, db)
        if ra != rb or set(aa) != set(ab): return f, l, "asym", [], [(str(ra), str(rb))]
        sites, bad, moved = [], [], False
        for nm in aa:
            if aa[nm] != ab[nm]:
                moved = True
                s, bb = classify(aa[nm], ab[nm]); sites += s; bad += bb
        return f, l, ("moved" if moved else "same"), sites, bad
    with ThreadPoolExecutor(a.jobs) as ex:
        for f, l, st, sites, bad in ex.map(ctask, [(f, l) for l in levels for f in files]):
            res.setdefault("comp|" + l, []).append({"pattern": os.path.relpath(f, a.tree), "status": st, "sites": sites, "bad": bad})

json.dump(res, open(os.path.join(a.out, "ident.json"), "w"))
print("cell\tpatterns\tmoved\tasym\tunexplained-movers\tsites(unbounded/bounded/back)\tsites-not-in-loop")
for k in sorted(res):
    rows = res[k]
    mv = [r for r in rows if r["status"] == "moved"]; asy = [r for r in rows if r["status"] == "asym"]
    unex = [r for r in mv if r["bad"] or not r["sites"]]
    kinds = {"unbounded": 0, "bounded": 0, "back": 0}; nl = 0
    for r in mv:
        for kind, _, _, op in r["sites"]:
            kinds[kind] += 1
            if not any(o.startswith(("for (", "while (")) for o in op if not o.startswith("FN:")): nl += 1
    print(f"{k}\t{len(rows)}\t{len(mv)}\t{len(asy)}\t{len(unex)}\t{kinds['unbounded']}/{kinds['bounded']}/{kinds['back']}\t{nl}")
