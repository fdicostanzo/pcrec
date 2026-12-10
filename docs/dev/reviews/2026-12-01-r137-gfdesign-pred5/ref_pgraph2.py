# r134: reference answers from pgraph (the predicate evidence model, read-only import), mark rule default (left).
import os, sys
T = sys.argv[1]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
sys.argv = [sys.argv[0]]
import pgraph as P
cases = [
 # N1: refused
 ("/a(?=b)/ & /a/", ["ab"]), ("/a\\b/ & /a/", ["a "]), ("/ab\\b/ & /a.*/", ["ab "]), ("/a(?<=xa)/ & /a/", ["xa"]),
 ("/a(?=bc)/ & /a/", ["abc"]), ("/(?<=a)b/ & /b/", ["ab"]), ("/\\ba/ & /a/", [" a"]),
 # N1: legal operands
 ("/a(?<=a)b/ & /ab/", ["ab", "xab"]), ("/a(?=b)b/ & /ab/", ["ab", "ac"]), ("/ab(?<=ab)c/ & /.*/", ["abc", "xabc"]),
 ("/a\\bb/ & /../", ["ab", "a b"]), ("/a(?=bc)bc/ & /.*/", ["abc", "abd"]),
 # N2
 ("/x${/a$/ & /a/}y/", ["xay"]), ("/\\d+/ & /^\\d$/", ["1", "12", "a12 1", "12 3"]), ("/x${/^a/ & /a/}y/", ["xay"]),
 # M1
 ("/^a|b/ & /./", ["a", "b", "cb"]), ("/b|^a/ & /.+/", ["b", "a"]), ("/x${/b|^a/ & /./}/", ["xb", "xa"]),
 # F1 / F6 regressions
 ("/a/ & /b*/", ["a"]), ("/a/ & ~/b*/", ["a"]), ("/ab/ & /a/", ["ab"]), ("/(?i)${/(?![ab])./}/", ["A", "a", "c", "C"]),
]
for text, subs in cases:
    env, f = P.make_env({}, {})
    try:
        p = P.Program(env, text, f)
        out = []
        for s in subs:
            fa = p.findall(s) if hasattr(p, "findall") else "n/a"
            out.append("%r: WHOLE %s SEARCHED %s FIND-ALL %s" % (s, "H" if p.whole(s) else "F", p.searched(s), fa))
        print("%-6s %-28s %s" % (P.MARK_RULE, text, " | ".join(out)))
    except P.FormError as e:
        print("%-6s %-28s ERROR %s (%s)" % (P.MARK_RULE, text, e.kind, e.args[-1] if e.args else ""))
