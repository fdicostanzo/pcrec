import os, sys
T = sys.argv[1]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
sys.argv = [sys.argv[0]]
import pgraph as P
for text, subs in [("/(?:x${/^a|b/ & /./})+/", ["xbxa","xaxa","xa","xbxb"]), ("/(?:${/^a|b/ & /./})+/", ["ba","ab","aa","bb"]),
                   ("/(?:${/b|^a/ & /.+/})+/", ["ba","aa"])]:
    env, f = P.make_env({}, {})
    try:
        p = P.Program(env, text, f)
        print(text, " | ".join("%r: WHOLE %s SEARCHED %s FIND-ALL %s" % (s, "H" if p.whole(s) else "F", p.searched(s), p.findall(s)) for s in subs))
    except P.FormError as e:
        print(text, "ERROR", e.kind, e.args[-1] if e.args else "")
    except Exception as e:
        print(text, "EXC", type(e).__name__, e)
