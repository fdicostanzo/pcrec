"""r130 witnesses: rev 1's rules (design_rev1.py) on r125's answer-level witnesses + the new ones."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_rev1 as D, pgraph as P
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
tag = "RES_MODE=%s HOST_ANCHOR=%s" % (D.RES_MODE, D.HOST_ANCHOR)

def show(name, e, subs, modes="WSF"):
    M = D.build(e)
    try:
        D.formability(M); form = "formable"
    except D.OperandContext as ex:
        form = "REFUSED operand-context (%s)" % ex
    parts = []
    for s in subs:
        p = []
        if "W" in modes: p.append("WHOLE %s" % ("H" if D.wholerun(M, s) else "F"))
        if "S" in modes: p.append("SEARCHED %s" % (D.run(M, s),))
        if "F" in modes: p.append("FIND-ALL %s" % (D.findall(M, s),))
        parts.append("%r: %s" % (s, " ".join(p)))
    print("%s | %-26s | query: %s | %s" % (tag, name, form, " | ".join(parts)))

print("== F1 (span rows first)")
show("/a/ & /b*/", AND(('rx', L("a")), L("b*")), ["a"])
show("/a/ & ~/b*/", AND(('rx', L("a")), L("b*"), True), ["a"])
show("/ab/ & /a/", AND(('rx', L("ab")), L("a")), ["ab"])
show("/\\d+/ & ~/7\\d*/", AND(('rx', L("\\d+")), L("7\\d*"), True), ["123", "712", "a7 12", "7 12 77 37"])
if D.RES_MODE == 'literal':
    sys.exit(0)
print("== F2 (operand-context)")
show("/\\d+/ & /^\\d$/", AND(('rx', L("\\d+")), L("^\\d$")), ["1", "12", "a12 1", "12 3"])
show("x${/a$/ & /a/}y", ('seq', ('rx', L("x")), AND(('rx', L("a$")), L("a")), ('rx', L("y"))), ["xay"])
show("/a(?=b)/ & /a/", AND(('rx', L("a(?=b)")), L("a")), ["ab"])
show("/a(?=bc)/ & /a/", AND(('rx', L("a(?=bc)")), L("a")), ["abc"])
print("== F6 (row-1 lookaround keeps its origin; the place-walk re-runs the table walk on the as-written node)")
r1 = L("(?![ab])."); P.apply_flag(r1, True)
M1 = D.build(('rx', r1))
r0w = L("(?![ab])."); r0 = L("(?![ab])."); P.apply_flag(r0, True)
look0 = [x for x in r0.xs if isinstance(x, P.Look)][0]; look0.x = [x for x in r0w.xs if isinstance(x, P.Look)][0].x
M0 = D.build(('rx', r0))
for nm, M in (("rev 1 (re-walk after placing)", M1), ("mutated: origin lost (rev 0)", M0)):
    print("%s | /(?i)${/(?![ab])./}/ %-30s WHOLE %s" % (tag, nm, " ".join("%s:%s" % (s, "H" if D.wholerun(M, s) else "F") for s in ["A", "a", "c", "C"])))
print("== NEW: operand pieces that read outside the stretch, against the 7.2 query as written")
show("/a\\b/ & /a/", AND(('rx', L("a\\b")), L("a")), ["a ", "ab"], "SF")
show("/ab\\b/ & /a.*/", AND(('rx', L("ab\\b")), L("a.*")), ["ab ", "abc"], "SF")
show("/a(?<=xa)/ & /a/", AND(('rx', L("a(?<=xa)")), L("a")), ["xa", "ya"], "SF")
show("/(?<=a)b/ & /b/", AND(('rx', L("(?<=a)b")), L("b")), ["ab"], "SF")
show("/\\ba/ & /a/", AND(('rx', L("\\ba")), L("a")), ["xa", " a"], "SF")
