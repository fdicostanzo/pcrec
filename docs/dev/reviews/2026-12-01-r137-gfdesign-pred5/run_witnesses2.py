"""r134 witnesses: rev 2's rules (design_rev2.py) on r130's N1/N2/N3 witnesses, r125's F1/F6 regressions, and the new
ones (M1 PEEK member, M3 final-pattern WHOLE)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_rev2 as D, pgraph as P
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
tag = "RES_MODE=%s HOST_ANCHOR=%s PEEK_MODE=%s QUERY=%s" % (D.RES_MODE, D.HOST_ANCHOR, D.PEEK_MODE, D.QUERY)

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

print("== N1 (formability by reach): must be REFUSED")
show("/a(?=b)/ & /a/", AND(('rx', L("a(?=b)")), L("a")), ["ab"], "S")
show("/a\\b/ & /a/", AND(('rx', L("a\\b")), L("a")), ["a ", "ab"], "S")
show("/ab\\b/ & /a.*/", AND(('rx', L("ab\\b")), L("a.*")), ["ab ", "abc"], "S")
show("/a(?<=xa)/ & /a/", AND(('rx', L("a(?<=xa)")), L("a")), ["xa", "ya"], "S")
print("== N1: must STAY refused")
show("/a(?=bc)/ & /a/", AND(('rx', L("a(?=bc)")), L("a")), ["abc"], "S")
show("/(?<=a)b/ & /b/", AND(('rx', L("(?<=a)b")), L("b")), ["ab"], "S")
show("/\\ba/ & /a/", AND(('rx', L("\\ba")), L("a")), ["xa", " a"], "S")
print("== N1: legal operands must still build (formable)")
show("/a(?<=a)b/ & /ab/", AND(('rx', L("a(?<=a)b")), L("ab")), ["ab", "xab"], "WSF")
show("/a(?=b)b/ & /ab/", AND(('rx', L("a(?=b)b")), L("ab")), ["ab", "ac"], "WSF")
show("/ab(?<=ab)c/ & /.*/", AND(('rx', L("ab(?<=ab)c")), L(".*")), ["abc", "xabc"], "WSF")
show("/a\\bb/ & /../", AND(('rx', L("a\\bb")), L("..")), ["ab", "a b"], "WSF")
show("/a(?=bc)bc/ & /.*/", AND(('rx', L("a(?=bc)bc")), L(".*")), ["abc", "abd"], "WSF")
show("/a(?<=xa)/ (no &)", ('rx', L("a(?<=xa)")), ["xa", "ya"], "WSF")
print("== N2 (host anchors, anchor-only checker bodies)")
show("x${/a$/ & /a/}y", ('seq', ('rx', L("x")), AND(('rx', L("a$")), L("a")), ('rx', L("y"))), ["xay"], "WSF")
show("/\\d+/ & /^\\d$/", AND(('rx', L("\\d+")), L("^\\d$")), ["1", "12", "a12 1", "12 3"], "WSF")
show("x${/^a/ & /a/}y", ('seq', ('rx', L("x")), AND(('rx', L("^a")), L("a")), ('rx', L("y"))), ["xay"], "WSF")
print("== M1 (NEW): a host `^` on one branch only; the PEEK member under 3.4's dead span rows")
show("/^a|b/ & /./", AND(('rx', L("^a|b")), L(".")), ["a", "b", "cb"], "WSF")
show("/b|^a/ & /.+/", AND(('rx', L("b|^a")), L(".+")), ["b", "a"], "WSF")
show("x${/b|^a/ & /./}", ('seq', ('rx', L("x")), AND(('rx', L("b|^a")), L(".")),), ["xb", "xa"], "WSF")
print("== F1 regressions (span rows first)")
show("/a/ & /b*/", AND(('rx', L("a")), L("b*")), ["a"])
show("/a/ & ~/b*/", AND(('rx', L("a")), L("b*"), True), ["a"])
show("/ab/ & /a/", AND(('rx', L("ab")), L("a")), ["ab"])
show("/\\d+/ & ~/7\\d*/", AND(('rx', L("\\d+")), L("7\\d*"), True), ["123", "712", "a7 12", "7 12 77 37"])
print("== F6 regression (row-1 lookaround keeps its origin; the walk re-runs on the as-written node)")
r1 = L("(?![ab])."); P.apply_flag(r1, True)
M1 = D.build(('rx', r1))
print("%s | /(?i)${/(?![ab])./}/ rev 2 (re-walk after placing)  WHOLE %s" % (tag, " ".join("%s:%s" % (s, "H" if D.wholerun(M1, s) else "F") for s in ["A", "a", "c", "C"])))
print("== N3 / M3 (WHOLE): rev 2's inside form, the post-filter, and the final pattern's anchored entry (7.2)")
for pat, subs in (("(?:a|ab)(?!ab)", ["ab", "a", "abab"]), ("a|ab", ["ab", "a"]), ("(?:a|ab)(?=b)b", ["ab", "abb"]),
                  ("a(?=b)|ab", ["ab"])):
    M = D.build(('rx', L(pat))); rx = re.compile(pat)
    for s in subs:
        print("%-18s %-6r python fullmatch %-5s | inside (3.4 :316) %-5s | post-filter (r125 wholerun) %-5s | anchored entry + end==n (7.2 :581) %s"
              % (pat, s, rx.fullmatch(s) is not None, D.wholein(M, s), D.wholerun(M, s), D.anchored_post(M, s)))
