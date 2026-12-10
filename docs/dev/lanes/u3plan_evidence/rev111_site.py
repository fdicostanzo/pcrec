#!/usr/bin/env python3
"""u3rev111 (checkers.md REVISION 11.1, r194 F4): THE DESIGNED SITE COLUMN.
rev11_arms.tsv's SITE_rev11 is computed by rev11_arms.py's `site()` from the
counter build's observables; it is NOT the design's expectation on three
cells. This script commits the DESIGNED column: SITE_rev11 with exactly the
three overrides below, each with its reason (the design's own rule decides
them, not the counter), and prints (a) the per-(pin, arm) designed column, (b)
the cells where the designed column differs from SITE_rev11 (must be exactly
the three), (c) the per-site counts. Input: rev11_arms.tsv beside this file.
Output: rev111_site.txt (committed). stdlib only; no compiles."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
# (pattern, arm) -> (designed site, reason)
OVERRIDE = {
    ("(?<=a{9000})x(?=y{9000})", "auto"):
        ("A", "the designed pass sums both entries (18,002) before any checker; the "
              "counter has no pass: it refuses its first checker at N1 first (lb 9,001), so its SITE reads C"),
    ("x(?=(?:y{1,50000}){3})", "dfa"):
        ("C", "the NFA cap fires under --engine=dfa too (today's default refuses there as well, with a "
              "different text); the column's rc-only test read `none`"),
    ("(?:y{1,50000}){3}(?<=ab)c", "dfa"):
        ("C", "the same NFA cap, before any entry; same reason as the pin above"),
}
rows = list(csv.DictReader(open(os.path.join(HERE, "rev11_arms.tsv")), delimiter="\t"))
pins = [r for r in rows if r["group"] != "small"]
diff, counts, keys = [], {}, set()
print("pin_tag\tarm\tSITE_rev11\tSITE_designed\tpattern")
for r in pins:
    key = (r["pattern"], r["arm"])
    o = OVERRIDE.get(key)
    if o: keys.add(key)
    des = o[0] if o else r["SITE_rev11"]
    if des != r["SITE_rev11"]: diff.append((r, des, o[1]))
    counts[(r["arm"], des)] = counts.get((r["arm"], des), 0) + 1
    print("%s\t%s\t%s\t%s\t%s" % (r["tag"], r["arm"], r["SITE_rev11"], des, r["pattern"]))
print()
print("pin rows per arm (auto): %d" % sum(1 for r in pins if r["arm"] == "auto"))
print("cells where SITE_designed != SITE_rev11: %d" % len(diff))
for r, des, why in diff:
    print("  %s / %s: %s -> %s: %s" % (r["pattern"], r["arm"], r["SITE_rev11"], des, why))
miss = set(OVERRIDE) - keys
print("override keys matching no row: %d" % len(miss))
for (a, b) in sorted(counts): print("count arm=%s site=%s: %d" % (a, b, counts[(a, b)]))
sys.exit(1 if len(diff) != 3 or miss else 0)
