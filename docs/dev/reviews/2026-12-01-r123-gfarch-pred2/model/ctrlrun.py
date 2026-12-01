#!/usr/bin/env python3
"""r123 controls: the readings rev 1 rules OUT, on the named witnesses (left mark)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wmodel as W, wrun as R
P = W.P; P.MARK_RULE = "left"
CASES = [("C4", {"WALK": "closure", "CLOS": "all", "MINUS": "narrow", "LOOK": "walk"}, "language-level closure (rev 0 literal)"),
         ("L4", {"WALK": "closure", "CLOS": "open", "MINUS": "narrow", "LOOK": "opset"}, "walk stops at a regex-text lookaround (by kind)"),
         ("N2", {"WALK": "closure", "CLOS": "open", "MINUS": "noop", "LOOK": "walk"}, "-i does nothing (no narrowing / no decided record)")]
pop = {p[0]: p for p in R.POP}
for pid, v, why in CASES:
    _, text, files, binds, alpha, ruled, pcre = pop[pid]
    W.V.update(v)
    B = W.answers(W.build("b", text, files, binds), R.subjects(alpha, 4), R.subjects(alpha, 3))
    print("%s %s [%s]: WHOLE AB=%s A=%s" % (pid, text, why, B.get(("W","AB")), B.get(("W","A"))))
