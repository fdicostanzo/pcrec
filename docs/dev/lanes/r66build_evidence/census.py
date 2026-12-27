#!/usr/bin/env python3
"""r66build census: compile every corpus pattern (emit_sweep's population,
--features all, -o -) at the given extra args, find each pf_memchr_use text
(`const void *q = memchr(S + LO, B, N[ - 1] - LO);` with LO an identifier),
and classify its enclosing lexical blocks: inside a for/while loop or not.
Usage: census.py PCREC TREE OUTDIR [extra args...]"""
import os, re, sys, subprocess, json
from concurrent.futures import ThreadPoolExecutor
pcrec, tree, out = sys.argv[1], sys.argv[2], sys.argv[3]
extra = sys.argv[4:]
sys.path.insert(0, os.path.join(tree, "scripts"))
import emit_sweep as es
pats = es.distinct_patterns(es.enumerate_corpus(pcrec, tree, 60))
PF = re.compile(rb'^(\s*)const void \*q = (?:[^;]*\? [^;]* : )?memchr\((\w+) \+ (\w+), (\d+), (\w+)( - 1)? - (\w+)\);$')
def ctx(lines, i):
    """Openers of the blocks enclosing line i (innermost first), by brace depth."""
    depth, opens = 0, []
    for j in range(i - 1, -1, -1):
        l = lines[j]
        # strip strings/comments crudely
        s = re.sub(rb'"(\\.|[^"\\])*"', b'""', l)
        s = re.sub(rb"'(\\.|[^'\\])*'", b"''", s)
        s = re.sub(rb'//.*', b'', s)
        for ch in reversed(s):
            if ch == ord('}'): depth += 1
            elif ch == ord('{'):
                if depth == 0: opens.append(l.strip()[:90].decode('latin-1'))
                else: depth -= 1
        if l.startswith(b'static') or l.startswith(b'int ') or l.startswith(b'size_t '):
            if l.rstrip().endswith(b')') or b'(' in l: break
    return opens
def loopy(o):
    return bool(re.match(r'(for \(|while \(|\} while|do \{)', o)) and not o.startswith('do {') or o.startswith('for (')
def one(item):
    k, pat = item
    argv = [pcrec, "-p", "rx", "--features", "all"] + extra + ["-o", "-", "--pattern", pat]
    try:
        r = subprocess.run(argv, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return k, pat, "timeout", []
    if r.returncode: return k, pat, "refused", []
    lines = r.stdout.split(b"\n")
    hits = []
    for i, l in enumerate(lines):
        m = PF.match(l)
        if m and b'+' not in m.group(3):
            o = ctx(lines, i)
            hits.append({"line": i + 1, "text": l.strip().decode('latin-1'),
                         "openers": o, "loop": any(x.startswith(('for (', 'while (')) for x in o),
                         "prev": [x.strip().decode('latin-1') for x in lines[max(0,i-3):i]]})
    return k, pat, "ok", hits
items = list(enumerate(pats))
os.makedirs(out, exist_ok=True)
res = []
with ThreadPoolExecutor(6) as ex:
    for k, pat, st, hits in ex.map(one, items):
        res.append({"k": k, "pattern": pat.decode('latin-1') if isinstance(pat, bytes) else pat, "status": st, "hits": hits})
json.dump(res, open(os.path.join(out, "census.json"), "w"), indent=0)
n = len(res); nh = sum(1 for r in res if r["hits"]); nl = sum(1 for r in res for h in r["hits"] if not h["loop"])
print(f"patterns {n} with-pf-memchr {nh} hits {sum(len(r['hits']) for r in res)} not-in-lexical-loop {nl}")
