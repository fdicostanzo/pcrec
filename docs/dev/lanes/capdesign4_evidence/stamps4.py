#!/usr/bin/env python3
"""lane capdesign4 (r359 ASKERS-2, COORD-1; brief item 4): over the census (pop.json rows `census`),
(1) today's artifact from the trial with every repair in it equals BASE's (U4a, no trial), byte for byte;
(2) RX_END_WINDOW on the split with the old need (FIX2=0) and the per-hand one (FIX2=1), against the group-free twin's and against the clamp in the text;
(3) how many split artifacts move each stamp against today, as section 4.5 counts them.
  BASE= TRIAL= python3 stamps4.py pop.json OUTDIR"""
import collections, json, os, re, subprocess, sys
import edge4 as G
P = json.load(open(sys.argv[1])); O = sys.argv[2]; BASE = os.environ["BASE"]; TR = G.TRIAL
c = collections.Counter(); mv = collections.Counter(); old = []; ew = collections.Counter()
def st(s): return dict(re.findall(r"^#define (RX_\w+) +(.*?)\s*$", s, re.M))
def go(exe, mode, x, *a):
    G.TRIAL = exe; r = G.emit(*a, mode, O + "/s", extra=x); return None if r[0] is None else r[0] + r[1]
for tag, enc, fl, pat in P:
    a = (pat, enc, fl); t = go(TR, "today", (), *a); b = go(BASE, "today", (), *a)
    if t is None or b is None: c["refused alike" if t == b else "REFUSED DIFFERENTLY"] += 1; continue
    c[tag, "today == BASE" if t == b else "TODAY MOVED"] += 1
    if tag != "census": continue
    s0 = go(TR, "inline", (("FIX2", "0"),), *a); s1 = go(TR, "inline", (("FIX2", "1"),), *a)
    if G.SPLIT not in s1: c["not split"] += 1; continue
    c["split"] += 1; G.X, sv = G.X + ["--no-captures"], G.X; n = go(TR, "today", (), *a); G.X = sv
    k = "RX_END_WINDOW"; clamp = bool(re.search(r"end_window|search_from = subject_length -|subject_length - \d+[^;]*> search_from", s1))
    A, S0, S1, N = st(t), st(s0), st(s1), st(n)
    ew["old need %s, per hand %s" % ("= twin" if S0[k] == N[k] else "!= twin", "= twin" if S1[k] == N[k] else "!= twin"), S1["RX_DFA_SCAN"]] += 1
    if S0[k] != S1[k]: old.append((pat, S0[k], S1[k], N[k]))
    c["text equal but for the stamp" if s0.replace('%s %s' % (k, S0[k]), "") == s1.replace('%s %s' % (k, S1[k]), "") else "TEXT MOVED BY FIX2"] += 1
    for q in set(A) | set(S1):
        if A.get(q) != S1.get(q): mv[q] += 1
for d in (c, ew): print(*("%d  %s" % (v, k) for k, v in d.items()), sep="\n")
print("stamps that move, split against today:", *("%s %d" % kv for kv in mv.most_common()))
print(len(old), "patterns whose RX_END_WINDOW the per-hand need corrects:"); print(*("  %s  %s -> %s (twin %s)" % x for x in old[:12]), sep="\n")
