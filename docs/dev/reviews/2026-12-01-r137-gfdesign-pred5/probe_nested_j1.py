"""r137 probe: host `^` in NESTED and SEQUENTIAL spans (shapes outside r136's 90-program sweep), predmodel's arm vs
pgraph; plus SEARCHED state counts (cap 5000). Every subject over 'ab' to length 4."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predmodel_j1 as D
P = D.P; L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
def rx(s): return ('rx', L(s))
inner = AND(rx("^a|b"), L("."))
inner2 = AND(rx("b|^a"), L(".+"))
progs = [
  ("/${/^a|b/ & /./}${/^a|b/ & /./}/", ('seq', inner, AND(rx("^a|b"), L(".")))),
  ("/^${/^a|b/ & /./}b/ & /../", AND(('seq', rx("^"), inner, rx("b")), L(".."))),
  ("/${/^a|b/ & /./}b/ & /^.b/", AND(('seq', inner, rx("b")), L("^.b"))),
  ("/(?:${/^a|b/ & /./}b)+/ & /.+/", AND(('plus', ('seq', inner, rx("b"))), L(".+"))),
  ("/(?:${/b|^a/ & /.+/})+a/", ('seq', ('plus', inner2), rx("a"))),
  ("/${/^a|b/ & /./}/ & ~/b/", AND(inner, L("b"), True)),
]
tag = "PEEK_MODE=%s%s" % (D.PEEK_MODE, (" PEEK_LIFE=%s PEEK_READ=%s" % (D.PEEK_LIFE, D.PEEK_READ)) if D.PEEK_MODE == 'member' else "")
subs = [""] + ["".join(t) for n in range(1, 5) for t in itertools.product("ab", repeat=n)]
tot = bad = 0
for text, e in progs:
    env, f = P.make_env({}, {})
    try: p = P.Program(env, text, f)
    except P.FormError as ex: print("%s | %-34s pgraph ERROR %s" % (tag, text, ex.kind)); continue
    except Exception as ex: print("%s | %-34s pgraph PARSE %r" % (tag, text, ex)); continue
    try:
        M = D.build(e); D.formability(M)
    except Exception as ex: print("%s | %-34s model %r" % (tag, text, ex)); continue
    sp = lambda m: None if m is None else (m[1], m[1] + len(m[0]))
    pb = 0; ex1 = None
    for s in subs:
        tot += 1
        ref = (p.whole(s), sp(p.searched(s)), [sp(m) for m in p.findall(s)])
        got = (D.wholein(M, s), D.run(M, s), D.findall(M, s))
        if ref != got:
            bad += 1; pb += 1
            if ex1 is None: ex1 = (s, got, ref)
    n = D.count_states(M, cap=5000)
    print("%s | %-34s subjects %d mismatches %d SEARCHED states %s %s" % (tag, text, len(subs), pb, n, ("first " + repr(ex1)) if ex1 else ""))
print("%s | nested/sequential probe: subjects %d mismatches %d" % (tag, tot, bad))
