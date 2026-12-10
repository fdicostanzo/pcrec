import os, sys, re, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D, pgraph as P
def AND(a, b, neg=False): return ('and', a, (b, neg))
progs = [
  ("(?:([a-z]+ & .*x.*),)+", ('loop', AND(('rx', D.lit("[a-z]+")), D.lit(".*x.*")), D.lit(",")),
   "/(?:${/[a-z]+/ & /.*x.*/},)+/", r"(?:(?=[a-z]*x)[a-z]+,)+"),
  ("(?:([a-z]+ & ~.*x.*),)+", ('loop', AND(('rx', D.lit("[a-z]+")), D.lit(".*x.*"), True), D.lit(",")),
   "/(?:${/[a-z]+/ & ~/.*x.*/},)+/", r"(?:(?![a-z]*x)[a-z]+,)+"),
  ("(?:(a(?=ab)|[ab]) & [ab]b?),)+ lookahead+span in a loop", ('loop', AND(('rx', D.lit("(?:a(?=ab)|[ab])[ab]?")), D.lit("[ab]b?")), D.lit(",")),
   None, None),
]
alpha = "axb,"
for name, e, ptext, pyre in progs:
    M = D.build(e)
    n = D.count_states(M, cap=60000)
    line = "%-52s design states=%s" % (name, n)
    if ptext:
        env = P.Env(); f = env.file("prog"); P.CUR_ENV[0] = env
        ref = P.Program(env, ptext, f)
        dm = P.determinize(ref.nfa).minimize()
        mism = tot = 0
        for L in range(0, 7):
            for t in itertools.product(alpha, repeat=L):
                s = "".join(t); tot += 1
                a = D.wholerun(M, s); b = re.fullmatch(pyre, s) is not None; c = ref.whole(s)
                if not (a == b == c): mism += 1
        line += "  pgraph min=%d  WHOLE vs python re + pgraph: %d mismatches / %d subjects (len 0-6)" % (len(dm.T), mism, tot)
    print(line, flush=True)
