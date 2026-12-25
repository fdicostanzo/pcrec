"""fourway.py TREE L M B P OUT.json [JOBS] -- the movers of a merge against each parent's own.
L = lane/landnb, M = the merge, B = the pair branch's base (main), P = the pair branch. Every distinct corpus pattern of
TREE, byte and utf8, default and forced VM. The abi digits are set aside. A cell MEETS when the merge's step L->M is not
the branch's step B->P: one side moves and the other does not, or both move and the needed-byte change moved B->L too."""
import sys, os, re, json, collections, concurrent.futures as cf
sys.dont_write_bytecode = True
tree, L, M, B, P, out = sys.argv[1:7]; jobs = int(sys.argv[7]) if len(sys.argv) > 7 else 4
sys.path.insert(0, tree + "/scripts")
import emit_sweep as E
pats = E.distinct_patterns(E.enumerate_corpus(M, tree, 60))
ABI = re.compile(rb"\b(?:118|119|120|121)\b")
def cell(k):
    enc, eng, p = k; h = {}
    for n, b in (("L", L), ("M", M), ("B", B), ("P", P)):
        ok, c, e = E.compile_stream_c(b, p, 60, engine=eng, extra=("-e", enc))
        h[n] = E.sha(ABI.sub(b"ABI", c)) if ok else "refused " + re.sub(r"\d+", "N", str(e))[:150]
    return k, h
keys = [(e, g, p) for e in ("byte", "utf8") for g in (None, "vm") for p in pats]
R = collections.defaultdict(list); n = collections.Counter()
with cf.ThreadPoolExecutor(jobs) as ex:
    for (e, g, p), h in ex.map(cell, keys, chunksize=1):
        a = e + ("-vm" if g else ""); n[a] += 1
        merge, pair, need = h["L"] != h["M"], h["B"] != h["P"], h["B"] != h["L"]
        ty = "merge=%d pair=%d needed=%d" % (merge, pair, need)
        if merge or pair: R[a + " " + ty].append(ascii(p.decode("latin1"))[1:-1])
json.dump(R, open(out, "w"), indent=1)
print(dict(n))
for k in sorted(R): print(k, len(R[k]))
