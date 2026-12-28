"""guide_table.py TIME.tsv -- the table of docs/guide/tuning-and-limits.md ("A `^` on only some branches"): cycles a byte in
one pass (new) and the older way (the mean of the two copies of today's code), from the night's run of lane carettime
(2026-12-27, /var/tmp/pcrec-pcrec/scratch/carettime/time.tsv). Medians over a cell's rounds; the ordinary row is the
median over the find-all cells of the listed patterns. After r405's top.py. Run with python3 -B."""
import collections, os, statistics as st, sys
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [L + "/carettime_evidence", L + "/reread_evidence"]
import ana  # noqa: E402
cells, (D, _, _) = ana.cells(), ana.load(sys.argv[1])
T = collections.defaultdict(list)
for key, d in D.items():
    c = cells.get(key)
    if not c or not {"today", "twin", "new"} <= set(d):
        continue
    m = {a: st.median(d[a].values()) for a in d}
    old = (m["today"] + m["twin"]) / 2
    row = (m["new"] / c.size, old / c.size, m["new"] / old, c.enc, c.text, c.pat[:60])
    if c.grp == "listed" and c.call == "A" and c.text.startswith("ord"):
        T["ordinary"].append(row)
    if c.grp == "page" and c.text.startswith("p0-"):
        T[c.text[3:].rsplit(".", 1)[0] + " " + c.call].append(row)
o = T.pop("ordinary")
print("ordinary, listed patterns, %d cells: new %.2f old %.2f, ratio %.2f" % (len(o), *(st.median(x[i] for x in o) for i in range(3))))
for k in sorted(T):
    x = max(T[k], key=lambda r: r[2])
    print("%s, the worst of %d cells: new %.2f old %.2f, ratio %.1f  %s %s %s" % (k, len(T[k]), *x))
