#!/usr/bin/env python3
"""spansdes evidence: the mass of an EXIT (or stop) set under pcrec's SHIPPED
byte-rate prior (src/findings/default.rxt, analysis `default`, the `freq`
block's 256 `row HH N` lines, normalised to 1,000,000), and the expected run
1/mass. The prior is AUTHORED, not measured (its own header: "a prior and not a
promise"), and serves `byte` only (-e utf8 answers NONE). Read-only.

Usage: python3 -I prior_mass.py TREE
"""
import os
import re
import sys

SETS = [
    ("lar/pwd [^\\n] EXIT {\\n}", [10]),
    ("qd EXIT {\",'}", [34, 39]),
    ("js EXIT {f,n,t}", [ord("f"), ord("n"), ord("t")]),
    ("qs EXIT {\",\\n}", [34, 10]),
    ("hb EXIT [0x80,0xff]", list(range(128, 256))),
    ("at EXIT ws6 (\\S's complement)", [32, 9, 10, 13, 11, 12]),
    ("eq EXIT {=}", [61]),
]


def main():
    t = open(os.path.join(sys.argv[1], "src/findings/default.rxt")).read().split("analysis default", 1)[1]
    c = {int(a, 16): int(b) for a, b in re.findall(r"^\s*row ([0-9a-f]{2}) ([0-9]+)\s*$", t, re.M)[:256]}
    tot = sum(c.values())
    print(f"# rows {len(c)} total {tot}")
    for name, bs in SETS:
        m = sum(c.get(b, 0) for b in bs) / tot
        print(f"{name}\tmass_ppm={m * 1e6:.0f}\texpected_run={1 / m:.1f}")


if __name__ == "__main__":
    main()
