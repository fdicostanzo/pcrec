# family 1/2 reference answers from pgraph (the evidence model), WHOLE mode, both mark rules
import os, sys
T = sys.argv[1]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
sys.argv = [sys.argv[0]]
import pgraph as P
cases = [
 ("/(?i)${C}/", {}, {"C": ("prog", "/[a-z]x/ & /[A-Z]x/")}, ["ax", "AX", "aX", "Ax"]),
 ("/(?i)${A & A}/", {}, {"A": ("prog", "/(?-i)ab/")}, ["AB", "ab", "aB"]),
 ("/(?i)${A}/", {}, {"A": ("prog", "/(?-i)ab/")}, ["AB", "ab"]),
 ("/(?i)${A & A}/", {}, {"A": ("prog", "/ab/")}, ["AB", "ab"]),
 ("/(?i)${/ab/ & /(?-i)a./}/", {}, {}, ["AB", "ab", "aB", "Ab"]),
 ("/(?i)${/(?-i)a./ & /ab/}/", {}, {}, ["AB", "ab", "aB", "Ab"]),
 ("/(?-i)${A}/", {"lib": {"i": True}}, {"A": ("lib", "/abc/")}, ["ABC", "abc"]),
 ("/${A}/", {"lib": {"i": True}}, {"A": ("lib", "/abc/")}, ["ABC", "abc"]),
 ("/(?-i)${C}/", {"lib": {"i": True}}, {"C": ("lib", "/[a-z]x/ & /ax/")}, ["ax", "AX", "Ax"]),
 ("/(?-i)${C}/", {"lib": {"i": True}}, {"C": ("lib", "/ax/ & /[a-z]x/")}, ["ax", "AX", "Ax"]),
 ("/(?i)${/(?![ab])./}/", {}, {}, ["A", "a", "c", "C"]),
 ("/(?i)${/x(?!ab)../}/", {}, {}, ["xab", "xAb", "xcd"]),
 ("/(?i)${/x(?!ab)../ & /x.*/}/", {}, {}, ["xab", "xAb", "xcd"]),
 ("/x.*/ & /x(?!ab)../", {}, {}, ["xab", "xcd"]),
 ("/(?i)${/x.*/ & /x(?!ab)../}/", {}, {}, ["xab", "xAB", "xcd"]),
 ("/a(?=b)/ & /a/", {}, {}, ["a"]),
 ("/ab/ & /a/", {}, {}, ["ab"]),
 ("/a/ & /b*/", {}, {}, ["a"]),
 ("/a/ & ~/b*/", {}, {}, ["a"]),
 ("/ab/ & ~/a/", {}, {}, ["ab"]),
]
for text, files, binds, subs in cases:
    env, f = P.make_env(files, binds)
    try:
        p = P.Program(env, text, f)
        print("%-34s %-40s WHOLE %s | SEARCHED %s" % (P.MARK_RULE, text + " " + str(binds), " ".join("%s:%s" % (s, "H" if p.whole(s) else "F") for s in subs),
              " ".join("%s->%s" % (s, p.searched(s)) for s in subs[:2])))
    except P.FormError as e:
        print("%-34s %-40s ERROR %s" % (P.MARK_RULE, text + " " + str(binds), e.kind))
