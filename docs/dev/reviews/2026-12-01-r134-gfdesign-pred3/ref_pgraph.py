# r130: reference answers from pgraph (the predicate evidence model, read-only import). PGRAPH_MARK env picks the mark rule.
import os, sys
T = sys.argv[1]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
sys.argv = [sys.argv[0]]
import pgraph as P
cases = [
 ("/a/ & /b*/", ["a"]), ("/a/ & ~/b*/", ["a"]), ("/ab/ & /a/", ["ab"]),
 ("/\\d+/ & /^\\d$/", ["1", "12", "a12 1", "12 3"]),
 ("/x${/a$/ & /a/}y/", ["xay"]),
 ("/a(?=b)/ & /a/", ["ab"]),
 ("/(?i)${/(?![ab])./}/", ["A", "a", "c", "C"]),
 # new witnesses (r130)
 ("/a(?<=xa)/ & /a/", ["xa", "ya"]),
 ("/a\\b/ & /a/", ["a ", "ab"]),
 ("/a/ & /a(?=b)/", ["ab"]),
 ("/b/ & /(?<=a)b/", ["ab"]),
 ("/(?<=a)b/ & /b/", ["ab"]),
 ("/x${/a$b?/ & /a/}y/", ["xay"]),
 ("/x${/^a/ & /a/}y/", ["xay"]),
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
