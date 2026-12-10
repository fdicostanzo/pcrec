#!/usr/bin/env python3
"""u3rev101: the figures revision 10.1 restates, re-run from the committed
extracts (no new compile). Output: rev101_check.txt beside this script.
 - the movers' median bytes / instructions ratio (checkers.md rev 10's
   "movers' median x0.64", the owner fact's x0.63: r192 F17 (d))
 - site-C probe cost of (?<=a{8000})x from rev10_spot.txt (r192 F2)
 - the total compile ratio over the two populations (r192 F4)
Reads rev9_4a887001c.tsv, rev10_4a887001c.tsv, rev10_spot.txt; score10.py is
the instrument for the totals (its section 3 / section 6 lines are quoted)."""
import csv, os, re, statistics
EV = os.path.dirname(os.path.abspath(__file__))
num = lambda x: float(x)
R9 = {r["tag"]: r for r in csv.DictReader(open(os.path.join(EV, "rev9_4a887001c.tsv")), delimiter="\t")}
R10 = list(csv.DictReader(open(os.path.join(EV, "rev10_4a887001c.tsv")), delimiter="\t"))
mv = [r for r in R10 if r["src"].startswith(("corpus", "bench")) and r["T_eng"] == "dfa"
      and r["tag"] in R9 and R9[r["tag"]]["D_eng"] == "vm"]
def ratio(r, l, d):
    s = R9[r["tag"]]
    a = r[d] or s[d]; b = r[l] or s[l]
    return float(b) / float(a)
rb = sorted(ratio(r, "L_bytes", "D_bytes") for r in mv)
ri = sorted(ratio(r, "L_ins", "D_ins") for r in mv)
print("movers (corpus/bench, lever DFA, default VM): %d" % len(mv))
print("movers' median bytes ratio L/D: %.4f   instructions ratio: %.4f" % (statistics.median(rb), statistics.median(ri)))
sp = open(os.path.join(EV, "rev10_spot.txt")).read()
probe = int(re.search(r"probe: (\d+)", sp).group(1)); dflt = int(re.search(r"default: (\d+)\n", sp.split("site C")[1]).group(1))
print("site C (?<=a{8000})x: probe %d, default %d, compile (probe + default)/default = x%.2f" % (probe, dflt, (probe + dflt) / dflt))
