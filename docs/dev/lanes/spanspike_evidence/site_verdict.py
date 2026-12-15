#!/usr/bin/env python3
"""spanspike: the skip-or-step verdict PER STAY SITE (R1: the grain the kit's row decides at), predicted from
the site's run-length census (census_<m>.txt) priced by the crossover kernels' measured cost per run
(xover_<m>.tsv, the `geo` law: non-periodic runs), for the site's exit-set class: |EXIT| = 1 -> set nl,
|EXIT| 2-3 -> q2, else ws7. Cost per run at length L is interpolated linearly in L between measured points
(log2 buckets priced at their midpoint). An arm whose form does not apply to the set is n/a (it
would run the table). Prints per site: today's table step (Tt) total, each arm's total as a
ratio to Tt, the best arm, and the verdict (SKIP when the best arm beats Tt by more than 5 %, else STEP).
usage: site_verdict.py census_<m>.txt xover_<m>.tsv"""
import csv, re, sys
cen, xo = sys.argv[1], sys.argv[2]
cost = {}
for r in csv.DictReader(open(xo), delimiter="\t"):
    if r["law"] == "geo":
        cost.setdefault((r["set"], r["arm"]), []).append((int(r["L"]), float(r["ns_per_run"])))
for v in cost.values():
    v.sort()
def price(s, a, L):
    pts = cost[(s, a)]
    if L <= pts[0][0]:
        return pts[0][1]
    for (l0, c0), (l1, c1) in zip(pts, pts[1:]):
        if L <= l1:
            return c0 + (c1 - c0) * (L - l0) / (l1 - l0)
    l0, c0 = pts[-2]; l1, c1 = pts[-1]
    return c1 + (c1 - c0) * (L - l1) / (l1 - l0)
ARMS = ["N", "M", "W", "WT", "WM", "R8", "R16", "R32"]
print("| cell | subject | site | |EXIT| (set) | runs | median | " + " | ".join(ARMS) + " | best | verdict |")
print("|---" * (8 + len(ARMS)) + "|")
nexit = {}
for line in open(cen):
    if line.startswith("== "):
        _, cell, subj, forms = line.split()
        continue
    m = re.match(r"census site (\d+) calls (\d+) bytes (\d+)(.*)", line)
    if not m:
        continue
    site, calls = int(m.group(1)), int(m.group(2))
    hist = [(int(k), int(v)) for k, v in re.findall(r" =(\d+):(\d+)", m.group(4))]
    hist += [(int(int(k) * 1.5), int(v)) for k, v in re.findall(r" >=(\d+):(\d+)", m.group(4))]
    ne = nexit.get((cell, site))
    yield_rows = None
    import subprocess, os
    # the exit-set size of the site: re-run xform's report on the cell's source
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "linux")
    if (cell, site) not in nexit:
        sys.path.insert(0, here)
        import xform
        _, sites = xform.transform("Tt", open(os.path.join(here, "src", cell + ".c")).read())
        for s in sites:
            if s[0]:
                nexit[(cell, s[0])] = s[4]
    ne = nexit[(cell, site)]
    # an EXIT of exactly [0x80,0xff] (|EXIT| = 128) takes the sign-bit SWAR: priced as the one-test SWAR (nl)
    st = "nl" if ne in (1, 128) else "q2" if ne <= 3 else "ws7"
    base = sum(v * price(st, "Tt", L) for L, v in hist)
    rat = {a: sum(v * price(st, a, L) for L, v in hist) / base for a in ARMS}
    acc, med = 0, None
    for L, v in sorted(hist):
        acc += v
        if med is None and 2 * acc >= calls:
            med = L
    na = set(["N", "M"]) if st == "ws7" else set(["M"]) if ne == 128 else set()
    for a in na:
        rat[a] = None
    best = min((a for a in ARMS if rat[a] is not None), key=rat.get)
    print("| %s | %s | %d | %d (%s) | %d | %s | %s | %s | %s |" % (cell, subj.split(":")[0], site, ne, st, calls, med,
          " | ".join("n/a" if rat[a] is None else "%.2f" % rat[a] for a in ARMS), best, "SKIP" if rat[best] < 0.95 else "STEP"))
