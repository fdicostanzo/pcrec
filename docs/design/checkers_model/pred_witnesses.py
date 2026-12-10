"""r136 witnesses: rev 3's rules (design_rev3.py) on every witness of r125 / r130 / r134 plus r136's loop witnesses,
each line with pgraph's answer beside the model's (mark rule left). WHOLE = rev 3's WHOLE build (wholein, the end
anchor inside); the post-filter (wholerun) is printed only where it differs, as `post=`."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predmodel as D
P = D.P
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
tag = "PEEK_MODE=%s%s" % (D.PEEK_MODE, (" PEEK_LIFE=%s PEEK_READ=%s" % (D.PEEK_LIFE, D.PEEK_READ)) if D.PEEK_MODE == 'member' else "")
ndiff = [0, 0]
def pg(text, s):
    env, f = P.make_env({}, {})
    p = P.Program(env, text, f)
    sp = lambda m: None if m is None else (m[1], m[1] + len(m[0]))
    return ("H" if p.whole(s) else "F", sp(p.searched(s)), [sp(m) for m in p.findall(s)])
def show(ptext, e, subs, modes="WSF"):
    M = D.build(e)
    try:
        D.formability(M); form = "formable"
    except D.OperandContext as ex:
        form = "REFUSED (%s)" % ex
    try:
        env, f = P.make_env({}, {}); P.Program(env, ptext, f); pform = "formable"
    except P.FormError as ex:
        pform = "ERROR %s" % ex.kind
    parts = []
    for s in subs:
        w = "H" if D.wholein(M, s) else "F"; wp = "H" if D.wholerun(M, s) else "F"
        sr = D.run(M, s); fa = D.findall(M, s)
        if pform == "formable":
            ref = pg(ptext, s)
            agree = all(m != "W" or ref[0] == w for m in modes) and ("S" not in modes or ref[1] == sr) and ("F" not in modes or ref[2] == fa)
        else:
            ref = None; agree = True
        ndiff[0] += 1; ndiff[1] += (not agree)
        p = []
        if "W" in modes: p.append("WHOLE %s%s" % (w, "" if wp == w else " (post=%s)" % wp))
        if "S" in modes: p.append("SEARCHED %s" % (sr,))
        if "F" in modes: p.append("FIND-ALL %s" % (fa,))
        r = "" if ref is None else " [pgraph %s%s]" % ("AGREE" if agree else "DIFF: W %s S %s F %s" % ref, "")
        parts.append("%r: %s%s" % (s, " ".join(p), r))
    print("%s | %-28s | query: %s | pgraph: %s | %s" % (tag, ptext, form, pform, " | ".join(parts)))

print("== r130 N1 (formability by reach): must be REFUSED")
show("/a(?=b)/ & /a/", AND(('rx', L("a(?=b)")), L("a")), ["ab"], "S")
show("/a\\b/ & /a/", AND(('rx', L("a\\b")), L("a")), ["a ", "ab"], "S")
show("/ab\\b/ & /a.*/", AND(('rx', L("ab\\b")), L("a.*")), ["ab ", "abc"], "S")
show("/a(?<=xa)/ & /a/", AND(('rx', L("a(?<=xa)")), L("a")), ["xa", "ya"], "S")
print("== r130 N1: must STAY refused")
show("/a(?=bc)/ & /a/", AND(('rx', L("a(?=bc)")), L("a")), ["abc"], "S")
show("/(?<=a)b/ & /b/", AND(('rx', L("(?<=a)b")), L("b")), ["ab"], "S")
show("/\\ba/ & /a/", AND(('rx', L("\\ba")), L("a")), ["xa", " a"], "S")
print("== r130 N1: legal operands must build (formable)")
show("/a(?<=a)b/ & /ab/", AND(('rx', L("a(?<=a)b")), L("ab")), ["ab", "xab"])
show("/a(?=b)b/ & /ab/", AND(('rx', L("a(?=b)b")), L("ab")), ["ab", "ac"])
show("/ab(?<=ab)c/ & /.*/", AND(('rx', L("ab(?<=ab)c")), L(".*")), ["abc", "xabc"])
show("/a\\bb/ & /../", AND(('rx', L("a\\bb")), L("..")), ["ab", "a b"])
show("/a(?=bc)bc/ & /.*/", AND(('rx', L("a(?=bc)bc")), L(".*")), ["abc", "abd"])
print("== r130 N2 (host anchors, anchor-only checker bodies)")
show("/x${/a$/ & /a/}y/", ('seq', ('rx', L("x")), AND(('rx', L("a$")), L("a")), ('rx', L("y"))), ["xay"])
show("/\\d+/ & /^\\d$/", AND(('rx', L("\\d+")), L("^\\d$")), ["1", "12", "a12 1", "12 3"])
print("== r134 M1 (host `^` PEEK member)")
show("/x${/^a/ & /a/}y/", ('seq', ('rx', L("x")), AND(('rx', L("^a")), L("a")), ('rx', L("y"))), ["xay"])
show("/^a|b/ & /./", AND(('rx', L("^a|b")), L(".")), ["a", "b", "cb"])
show("/b|^a/ & /.+/", AND(('rx', L("b|^a")), L(".+")), ["b", "a"])
show("/x${/b|^a/ & /./}/", ('seq', ('rx', L("x")), AND(('rx', L("b|^a")), L("."))), ["xb", "xa"])
print("== r136 NEW: the PEEK member's lifetime (a host loop re-enters the span)")
show("/(?:${/^a|b/ & /./})+/", ('plus', AND(('rx', L("^a|b")), L("."))), ["ba", "ab", "aa", "bb", "bab"])
show("/(?:x${/^a|b/ & /./})+/", ('plus', ('seq', ('rx', L("x")), AND(('rx', L("^a|b")), L(".")))), ["xbxa", "xaxa", "xa", "xbxb"])
show("/(?:${/b|^a/ & /.+/})+/", ('plus', AND(('rx', L("b|^a")), L(".+"))), ["ba", "aa", "bba"])
show("/(?:${/^a/ & /./})+/", ('plus', AND(('rx', L("^a")), L("."))), ["a", "aa", "aaa"])
print("== r125 F1 regressions (span rows first)")
show("/a/ & /b*/", AND(('rx', L("a")), L("b*")), ["a"])
show("/a/ & ~/b*/", AND(('rx', L("a")), L("b*"), True), ["a"])
show("/ab/ & /a/", AND(('rx', L("ab")), L("a")), ["ab"])
show("/\\d+/ & ~/7\\d*/", AND(('rx', L("\\d+")), L("7\\d*"), True), ["123", "712", "a7 12", "7 12 77 37"])
print("== r125 F6 regression (row-1 lookaround keeps its origin)")
r1 = L("(?![ab])."); P.apply_flag(r1, True)
M1 = D.build(('rx', r1))
env, f = P.make_env({}, {}); pp = P.Program(env, "/(?i)${/(?![ab])./}/", f)
print("%s | /(?i)${/(?![ab])./}/  WHOLE %s | pgraph WHOLE %s" % (tag, " ".join("%s:%s" % (s, "H" if D.wholein(M1, s) else "F") for s in "AacC"),
      " ".join("%s:%s" % (s, "H" if pp.whole(s) else "F") for s in "AacC")))
print("== r130 N3 / r134 M3 (WHOLE): python fullmatch vs rev 3's WHOLE build (inside) vs the two plants")
for pat, subs in (("(?:a|ab)(?!ab)", ["ab", "a", "abab"]), ("a|ab", ["ab", "a"]), ("(?:a|ab)(?=b)b", ["ab", "abb"]),
                  ("a(?=b)|ab", ["ab"])):
    M = D.build(('rx', L(pat))); rx = re.compile(pat)
    for s in subs:
        print("%-18s %-6r python fullmatch %-5s | rev 3 WHOLE build (inside) %-5s | plant post-filter %-5s | plant anchored entry + end==n %s"
              % (pat, s, rx.fullmatch(s) is not None, D.wholein(M, s), D.wholerun(M, s), D.anchored_post(M, s)))
print("VERDICT %s | pgraph comparisons: %d subject lines, %d DIFF" % (tag, ndiff[0], ndiff[1]))   # r137 J3
