#!/usr/bin/env python3
# classify emit_sweep c-default movers by (engine, engine_sel) transition
import sys, os, re, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
W, base, new, movers, extra = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
sys.path.insert(0, W + "/scripts"); import emit_sweep as es
keys = set()
for l in open(movers):
    p = l.rstrip("\n").split("\t")
    if len(p) == 3 and p[0] == "c-default": keys.add(p[2])
pats = es.enumerate_corpus(new, W, 30)
sel = {}
for f, kind, pat in pats:
    k = f"{f}:{kind}:{pat[:60]!r}"
    if k in keys: sel[pat] = k
TMP = os.environ["TMPDIR"]
def stamps(b, pat, i, tag):
    out = f"{TMP}/cls_{tag}_{i}.c"
    r = subprocess.run([b, "-p", "rx", "--features", "all"] + extra + ["-o", out, "--pattern", pat], capture_output=True, timeout=120)
    if r.returncode: return ("REFUSED", "-")
    t = open(out, "rb").read().decode("latin1")
    e = re.search(r'#define RX_ENGINE "([^"]*)"', t); s = re.search(r'#define RX_ENGINE_SEL "([^"]*)"', t)
    return (e.group(1) if e else "?", s.group(1) if s else "?")
def one(a):
    i, pat = a
    return stamps(base, pat, i, "a"), stamps(new, pat, i, "b")
c = collections.Counter()
with ThreadPoolExecutor(16) as ex:
    for (ea, sa), (eb, sb) in ex.map(one, enumerate(sorted(sel))):
        c[f"{ea}/{sa} -> {eb}/{sb}"] += 1
print(f"keys={len(keys)} matched_patterns={len(sel)}")
for k, v in c.most_common(): print(f"{v}\t{k}")
