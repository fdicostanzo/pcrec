#!/usr/bin/env python3
"""witness driver: population x rules (a) vs (b) variants x PGRAPH_MARK left|either."""
import itertools
import os
import re as pyre
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wmodel as W  # noqa: E402
P = W.P

MAXW = int(os.environ.get("W_MAXW", "4"))
MAXS = int(os.environ.get("W_MAXS", "3"))

# (id, program, files, binds, alphabet, ruled {mode-key: value} with REC cite, pcre spelling)
POP = [
    # 1. GFF 4.2 witness (GFF:226ff; RULED in the spike as said yes to, REC:13713)
    ("G1", "/(?i)${/x(?!ab)../}/", {}, {}, "xXaAbBc",
     {("W", "xab"): False, ("W", "xAb"): False, ("W", "xcd"): True}, "(?i)x(?!ab).."),
    ("G2", "/(?i)${/x(?!ab)../ & /x.*/}/", {}, {}, "xXaAbBc",
     {("W", "xab"): True, ("W", "xAb"): True, ("W", "xcd"): True}, None),
    # 2. case-flag-by-spelling (REC:13713) + caseflag.out rows
    ("C1", "/(?i)${/[abAB]{2}/ & ~/ab/}/", {}, {}, "aAbB ",
     {("W", "ab"): True, ("W", "AB"): True, ("W", "aa"): True, ("S", "x ab bA"): (2, 4),
      ("F", "ab aa Ba"): ((0, 2), (3, 5), (6, 8))}, None),
    ("C2", "/(?i)${/(?!ab)[abAB]{2}/}/", {}, {}, "aAbB ",
     {("W", "ab"): False, ("W", "AB"): False, ("W", "aa"): True, ("S", "x ab bA"): (5, 7),
      ("F", "ab aa Ba"): ((3, 5), (6, 8))}, "(?i)(?!ab)[abAB]{2}"),
    ("C3", "/(?i)${A}/", {}, {"A": ("prog", "/(?-i)ab/")}, "aAbB-",
     {("W", "ab"): True, ("W", "AB"): False, ("W", "aB"): False, ("S", "-AB ab"): (4, 6),
      ("F", "ab AB aB"): ((0, 2),)}, "(?i)(?-i:ab)"),
    ("C4", "/(?i)${A & A}/", {}, {"A": ("prog", "/(?-i)ab/")}, "aAbB-",
     {("W", "ab"): True, ("W", "AB"): False, ("W", "aB"): False, ("S", "-AB ab"): (4, 6),
      ("F", "ab AB aB"): ((0, 2),)}, None),
    ("C5", "/(?i)${/[abAB]{2}/ & ~/(?i)ab/}/", {}, {}, "aAbB",
     {("W", "ab"): False, ("W", "AB"): False, ("W", "aa"): True, ("W", "Ab"): False}, None),
    ("C6", "any_case(/[abAB]{2}/ & ~/ab/)", {}, {}, "aAbB", {("W", "ab"): True, ("W", "aB"): True}, None),
    ("C7", "any_case(/[a-z]x/ & /[A-Z]x/)", {}, {}, "aAxX", {("W", "ax"): False, ("W", "AX"): False}, None),
    ("C8", "/(?i)${C}/", {}, {"C": ("prog", "/[a-z]x/ & /[A-Z]x/")}, "aAxX",
     {("W", "ax"): False, ("W", "AX"): False}, None),
    ("C9", "/(?i)id-${/[a-z]+/ & /b.*/}/", {}, {}, "iIdD-bBl",
     {("W", "ID-BL"): True, ("W", "id-bl"): True}, None),
    # 3a. an & operand writes its own flag
    ("D1a", "/(?i)${/(?-i)ab/ & /a./}/", {}, {}, "aAbB", {}, None),
    ("D1b", "/(?i)${/ab/ & /(?-i)a./}/", {}, {}, "aAbB", {}, None),
    ("D1c", "/${/(?i)ab/ & /a./}/", {}, {}, "aAbB", {}, None),
    ("D1d", "/(?-i)${/(?i)a./ & /.b/}/", {"prog": {"i": True}}, {}, "aAbB", {}, None),
    ("D1e", "/(?i)${/x(?!(?-i)ab)../ & /x.*/}/", {}, {}, "xaAbBc", {}, None),
    # 3b. regex-text lookaround under a place, no &
    ("L1", "/(?i)${/x(?=ab)../}/", {}, {}, "xXaAbBc", {}, "(?i)x(?=ab).."),
    ("L2", "/(?i)${/x(?!(?-i)ab)../}/", {}, {}, "xaAbBc", {}, "(?i)x(?!(?-i:ab)).."),
    ("L3", "/(?i)${/(?<!a)b/}/", {}, {}, "aAbBc", {}, "(?i)(?<!a)b"),
    ("L4", "/(?i)${/(?![ab])./}/", {}, {}, "aAbBc", {}, "(?i)(?![ab])."),
    # 3c. explicit -i at a hole over a binding in a weakly insensitive file (hole-flags REC:7809)
    ("H1", "/(?-i)${word}/", {"lib": {"i": True}}, {"word": ("lib", "/[a-z]b/")}, "aAbB",
     {("W", "ab"): True, ("W", "AB"): False}, "[a-z]b"),
    ("H2", "/(?i)${word}/", {}, {"word": ("lib", "/[a-z]b/")}, "aAbB",
     {("W", "ab"): True, ("W", "AB"): True}, "(?i)[a-z]b"),
    # ... and over an & result (minus-i-over-result, UNRULED, category 2 REC:13872)
    ("M1", "/(?-i)${word}/", {"lib": {"i": True}}, {"word": ("lib", "/[a-z]b/ & /a./")}, "aAbB", {}, None),
    ("M2", "/(?-i)${/[a-z]x/ & /.x/}/", {"prog": {"i": True}}, {}, "aAxX", {}, None),
    ("M3", "/(?-i)${/a./ & ~/ab/}/", {"prog": {"i": True}}, {}, "aAbBc", {}, None),
    # 3d. nested places
    ("N1", "/(?i)${/(?-i)${X}/}/", {}, {"X": ("prog", "/ab/")}, "aAbB", {}, "(?i)(?-i:ab)"),
    ("N2", "/(?i)${/(?-i)${X}/}/", {}, {"X": ("prog", "/ab/ & /a./")}, "aAbB", {}, None),
    ("N3", "/(?-i)${/(?i)${X}/}/", {"prog": {"i": True}}, {"X": ("prog", "/ab/ & /a./")}, "aAbB", {}, None),
    ("N4", "/(?i)${/(?-i)${X}/}/", {}, {"X": ("prog", "/x(?!ab)../ & /x.*/")}, "xaAbBc", {}, None),
    ("N5", "/(?i)${/c${X}/}/", {}, {"X": ("prog", "/x(?!ab)../ & /x.*/")}, "cxaAbB", {}, None),
    # 3e. ~ instead of &
    ("T1", "/(?i)${/x../ & ~/xab/}/", {}, {}, "xaAbBc", {}, None),
    ("T2", "/(?i)${/x../ & ~/x(?=ab)../}/", {}, {}, "xaAbBc", {}, None),
    ("T3", "/(?i)${/[ab]+/ & ~/a(?!b).*/}/", {}, {}, "aAbB", {}, None),
]

VARIANTS = []
for walk in ("descend", "closure"):
    for clos in (("open", "all") if walk == "closure" else ("open",)):
        for minus in ("narrow", "noop"):
            for look in ("walk", "opset"):
                VARIANTS.append({"WALK": walk, "CLOS": clos, "MINUS": minus, "LOOK": look})


def vname(v):
    return "%s/%s/%s/%s" % (v["WALK"], v["CLOS"], v["MINUS"], v["LOOK"])


def subjects(alpha, n):
    out = []
    for L in range(n + 1):
        out.extend("".join(t) for t in itertools.product(alpha, repeat=L))
    return out


def fmt(k, v):
    m, s = k
    return "%s %r -> %s" % ({"W": "WHOLE", "S": "SEARCHED", "F": "FIND-ALL"}[m], s, v)


def main():
    sel = sys.argv[1:]
    for mark in ("left", "either"):
        P.MARK_RULE = mark
        for (pid, text, files, binds, alpha, ruled, pcre) in POP:
            if sel and pid not in sel:
                continue
            ws = subjects(alpha, MAXW) + [k[1] for k in ruled if k[0] == "W"]
            ss = subjects(alpha, MAXS) + [k[1] for k in ruled if k[0] != "W"]
            A = W.answers(W.build("a", text, files, binds), ws, ss)
            # ruled check of (a)
            bad_r = [k for k in ruled if A.get(k, A.get("ERR")) != ruled[k]]
            line = "%s mark=%s %s : (a) %s" % (pid, mark, text, A.get("ERR", "ok"))
            line += "  ruled %d/%d" % (len(ruled) - len(bad_r), len(ruled)) if ruled else ""
            if bad_r:
                line += " RULED-MISMATCH " + "; ".join(fmt(k, A.get(k)) for k in bad_r)
            # oracle
            if pcre and "ERR" not in A:
                rx = pyre.compile(pcre)
                ob = 0
                for s in ws:
                    if bool(rx.fullmatch(s)) != A[("W", s)]: ob += 1
                for s in ss:
                    m = rx.search(s)
                    if (None if m is None else m.span()) != A[("S", s)]: ob += 1
                    if tuple(m.span() for m in rx.finditer(s)) != A[("F", s)]: ob += 1
                line += "  oracle(re) %d cases %s" % (len(ws) + 2 * len(ss), "AGREE" if ob == 0 else "DIFF %d" % ob)
            print(line, flush=True)
            for v in VARIANTS:
                W.V.update(v)
                B = W.answers(W.build("b", text, files, binds), ws, ss)
                if "ERR" in A or "ERR" in B:
                    if A.get("ERR") != B.get("ERR"):
                        print("   DIFF %-28s (a) %s  (b) %s" % (vname(v), A.get("ERR", "compiles"), B.get("ERR", "compiles")))
                    continue
                diffs = [k for k in A if A[k] != B[k]]
                rb = [k for k in ruled if B.get(k) != ruled[k]]
                if diffs:
                    wit = min(diffs, key=lambda k: (len(k[1]), k[0] != "W", k[1]))
                    print("   DIFF %-28s %d cases; min witness %s | (b) %s ; ruled-agree %d/%d%s" % (
                        vname(v), len(diffs), fmt(wit, A[wit]), B[wit], len(ruled) - len(rb), len(ruled),
                        (" RULED-BAD " + "; ".join(fmt(k, B.get(k)) for k in rb)) if rb else ""))
            print("   (%d WHOLE + %d SEARCHED + %d FIND-ALL cases per variant)" % (len(ws), len(ss), len(ss)))


if __name__ == "__main__":
    main()
