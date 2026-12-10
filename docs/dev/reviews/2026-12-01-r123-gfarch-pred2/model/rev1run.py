#!/usr/bin/env python3
"""r123: run r121's pool under rev 1's STATED rule (R2 (a)-(e), NOTE rev1 :265):
 walk stops at written &/~ (origin), closure widens/narrows only open/file edges of the RESULT (per edge,
 product carries marks), -i narrows (R2 (b)), regex-text lookarounds walked (R2 (d)).
 = r121 variant closure/open/narrow/walk.  Control: descend/open/narrow/walk (R-1 alone).
 Compared to (a) the spike's evaluate-where-written and to ruled answers; both mark rules."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wmodel as W, wrun as R
P = W.P
REV1 = {"WALK": "closure", "CLOS": "open", "MINUS": "narrow", "LOOK": "walk"}
CTRL = {"WALK": "descend", "CLOS": "open", "MINUS": "narrow", "LOOK": "walk"}
sel = sys.argv[1:]
for mark in ("left", "either"):
    P.MARK_RULE = mark
    for (pid, text, files, binds, alpha, ruled, pcre) in R.POP:
        if sel and pid not in sel: continue
        ws = R.subjects(alpha, R.MAXW) + [k[1] for k in ruled if k[0] == "W"]
        ss = R.subjects(alpha, R.MAXS) + [k[1] for k in ruled if k[0] != "W"]
        A = W.answers(W.build("a", text, files, binds), ws, ss)
        for nm, v in (("rev1", REV1), ("ctrl-R1-alone", CTRL)):
            W.V.update(v)
            B = W.answers(W.build("b", text, files, binds), ws, ss)
            if "ERR" in A or "ERR" in B:
                print("%s mark=%s %s %s: ERR a=%s b=%s" % (pid, mark, nm, text, A.get("ERR"), B.get("ERR"))); continue
            d = [k for k in A if A[k] != B[k]]
            rb = [k for k in ruled if B.get(k) != ruled[k]]
            extra = ""
            for key in (("W","AB"), ("W","A"), ("W","xab")):
                if key in B: extra += " %s=%s/(a)%s" % (key[1], B[key], A[key])
            print("%s mark=%s %-14s %s: vs(a) %d diffs; ruled-agree %d/%d;%s%s" % (
                pid, mark, nm, text, len(d), len(ruled)-len(rb), len(ruled), extra,
                (" MINDIFF " + R.fmt(min(d, key=lambda k:(len(k[1]),k[0]!="W",k[1])), "")) if d else ""))
