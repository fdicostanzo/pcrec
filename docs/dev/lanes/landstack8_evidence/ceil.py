"""ceil.py TREE BEFORE AFTER B_BEFORE B_AFTER [JOBS] -- the ceiling merge: what moves BEFORE->AFTER is only a lower
`.subject_ceiling`, and the same cells with the same figures as on lane/ceiling itself (B_BEFORE->B_AFTER)."""
import sys, re, collections, concurrent.futures as cf
sys.dont_write_bytecode = True
tree = sys.argv[1]; bins = sys.argv[2:6]; jobs = int(sys.argv[6]) if len(sys.argv) > 6 else 4
sys.path.insert(0, tree + "/scripts"); import emit_sweep as E
pats = E.distinct_patterns(E.enumerate_corpus(bins[1], tree, 60))
SC = re.compile(rb"\.subject_ceiling = (-?\d+)"); ABI = re.compile(rb"\b(?:118|119|120|121)\b")
def cell(k):
    e, g, p = k; r = []
    for b in bins:
        ok, c, err = E.compile_stream_c(b, p, 60, engine=g, extra=("-e", e))
        if not ok: r.append((None, "refused")); continue
        m = SC.search(c); r.append((int(m.group(1)) if m else None, E.sha(ABI.sub(b"A", SC.sub(b"SC", c)))))
    return k, r
n = collections.Counter(); show = []
with cf.ThreadPoolExecutor(jobs) as ex:
    for (e, g, p), (x, y, u, v) in ex.map(cell, [(e, g, p) for e in ("byte", "utf8") for g in (None, "vm") for p in pats]):
        a = e + ("-vm" if g else ""); n[a, "compiled"] += x[1] != "refused"; n[a, "limited"] += bool(x[0])
        if x[0] != y[0]:
            up = (y[0] or 1 << 60) > (x[0] or 1 << 60); n[a, "ROSE" if up else "lower"] += 1; n[a, "to 1"] += y[0] == 1
            if up: show.append(("ROSE", a, p, x[0], y[0]))
        if x[1] != y[1]: n[a, "OTHER BYTES"] += 1; show.append(("other bytes", a, p, x[0], y[0]))
        if (x[0], y[0]) != (u[0], v[0]): n[a, "not the branch's step"] += 1; show.append(("step", a, p, x[0], y[0], u[0], v[0]))
for k in sorted(n): print(*k, n[k])
for s in show[:60]: print(*s)
