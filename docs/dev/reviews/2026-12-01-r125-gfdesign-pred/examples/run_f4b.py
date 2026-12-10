import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D, pgraph as P
def AND(a, b, neg=False): return ('and', a, (b, neg))
cases = [("a+?", "a*", False, ["aaa", "xaaa"]), ("a*", "a+?", False, ["aaa", "xaaa"]), ("a+", "a*a*", False, ["aaa"]),
         ("(?:a|ab)(?:b|)", "ab", False, ["ab", "xab"]), ("[ab]+", "a.*", False, ["bab", "abab"]),
         ("\\d+", "7\\d*", True, ["a7 12", "712", "17"]), ("(?=a+)a", "a", False, ["aa", "ab"])]
for a, b, neg, subs in cases:
    M = D.build(AND(('rx', D.lit(a)), D.lit(b), neg))
    env = P.Env(); f = env.file("prog"); P.CUR_ENV[0] = env
    prog = "/%s/ & %s/%s/" % (a, "~" if neg else "", b)
    try:
        ref = P.Program(env, prog, f); rs = lambda s: ref.searched(s); rw = lambda s: ref.whole(s)
    except P.FormError as e:
        rs = rw = lambda s, e=e: "ERR:" + e.kind
    for s in subs:
        d = D.run(M, s, False); r = rs(s)
        print("%-24s %-6s SEARCHED design=%s pgraph=%s | WHOLE design=%s pgraph=%s" % (prog, s, d, r, D.wholerun(M, s), rw(s)))
