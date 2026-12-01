"""r136 K2: pgraph answers for predicate programs holding a product-row lookbehind AND a span-relative anchor (host or
checker body), the shapes rev 3's `attempt-look` row (a) would read as a start-of-subject node if its AST helper
descends into an A_BOOL."""
import os, sys
T = sys.argv[1]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
sys.argv = [sys.argv[0]]
import pgraph as P
for text, subs in [("/(?<=ab)c${/^x/ & /x/}/", ["abcx", "zbcx"]), ("/(?<=ab)c${/\\d+/ & /^\\d$/}/", ["abc1", "abc12"])]:
    env, f = P.make_env({}, {})
    try:
        p = P.Program(env, text, f)
        print("%-32s %s" % (text, " | ".join("%r: WHOLE %s SEARCHED %s FIND-ALL %s" % (s, "H" if p.whole(s) else "F", p.searched(s), p.findall(s)) for s in subs)))
    except P.FormError as e:
        print("%-32s ERROR %s" % (text, e.kind))
