#!/usr/bin/env python3
"""r123: minus-i-over-result is answer-bearing: rev 1's stated -i narrowing over an & result vs a -i that does nothing."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wmodel as W, wrun as R
P = W.P; P.MARK_RULE = "left"
pop = {p[0]: p for p in R.POP}
for pid, subj in (("M1", "AB"), ("M2", "AX"), ("M3", "AA")):
    _, text, files, binds, alpha, ruled, pcre = pop[pid]
    out = []
    for nm, minus in (("rev1-narrow", "narrow"), ("noop", "noop")):
        W.V.update({"WALK": "closure", "CLOS": "open", "MINUS": minus, "LOOK": "walk"})
        B = W.answers(W.build("b", text, files, binds), [subj], [])
        out.append("%s=%s" % (nm, B[("W", subj)]))
    print(pid, text, files, binds, "WHOLE", repr(subj), " ".join(out))
