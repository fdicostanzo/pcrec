#!/usr/bin/env python3
"""admit_check.py PCREC BEFORE_AFTER.txt... -- does the static test (price.py's needs) admit every pattern the memory cured?
FAIL if one that was cured would not have carried the memory."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reach
n = miss = 0
for f in sys.argv[2:]:
    for l in open(f, encoding="utf-8", errors="replace"):
        r = l.rstrip("\n").split("\t")
        if len(r) < 9 or r[7] not in ("cured", "less"): continue
        n += 1; ok = reach.one((r[8], ""))[2] is True; miss += not ok
        if not ok: print("missed:", r[8][:120])
print("admit_check: %s (%d cured patterns, %d not admitted)" % ("FAIL" if miss or not n else "OK", n, miss))
sys.exit(1 if miss or not n else 0)
