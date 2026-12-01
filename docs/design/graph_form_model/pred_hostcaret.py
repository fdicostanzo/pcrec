"""r136: host-`^` programs (a `^` in an `&` host, plain and inside a host loop around the span) under design_rev3's
PEEK arms, every subject over 'ab' to length 4, WHOLE (rev 3's WHOLE build) / SEARCHED / FIND-ALL against pgraph."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predmodel as D
P = D.P; L = D.lit
def AND(a, b): return ('and', a, (b, False))
hosts = ["^a", "^a|b", "b|^a", "(?:^a|b)+", "^(?:a|b)", "a?^b", "(?:a|^)b", "^a*b", "b*^a"]
chks = [".", ".+", "a.*", ".*b", "[ab]{1,2}"]
tag = "PEEK_MODE=%s%s" % (D.PEEK_MODE, (" PEEK_LIFE=%s PEEK_READ=%s" % (D.PEEK_LIFE, D.PEEK_READ)) if D.PEEK_MODE == 'member' else "")
subs = [""] + ["".join(t) for n in range(1, 5) for t in itertools.product("ab", repeat=n)]
tot = bad = progs = 0; ex = []
for h in hosts:
    for c in chks:
        for loop in (False, True):
            text = ("/(?:${/%s/ & /%s/})+/" if loop else "/%s/ & /%s/") % (h, c)
            e = AND(('rx', L(h)), L(c)); e = ('plus', e) if loop else e
            env, f = P.make_env({}, {})
            try: p = P.Program(env, text, f)
            except P.FormError: continue
            M = D.build(e); progs += 1
            sp = lambda m: None if m is None else (m[1], m[1] + len(m[0]))
            for s in subs:
                tot += 1
                ref = (p.whole(s), sp(p.searched(s)), [sp(m) for m in p.findall(s)])
                got = (D.wholein(M, s), D.run(M, s), D.findall(M, s))
                if ref != got:
                    bad += 1
                    if len(ex) < 5: ex.append((text, s, "model", got, "pgraph", ref))
# r137 J1: the NESTED / SEQUENTIAL shapes (r137's probe_nested.py), a population this sweep did not count before
def rx(s): return ('rx', L(s))
inner = AND(rx("^a|b"), L("."))
nested = [
  ("/${/^a|b/ & /./}${/^a|b/ & /./}/", ('seq', inner, AND(rx("^a|b"), L(".")))),
  ("/^${/^a|b/ & /./}b/ & /../", AND(('seq', rx("^"), inner, rx("b")), L(".."))),
  ("/${/^a|b/ & /./}b/ & /^.b/", AND(('seq', inner, rx("b")), L("^.b"))),
  ("/(?:${/^a|b/ & /./}b)+/ & /.+/", AND(('plus', ('seq', inner, rx("b"))), L(".+"))),
  ("/(?:${/b|^a/ & /.+/})+a/", ('seq', ('plus', AND(rx("b|^a"), L(".+"))), rx("a"))),
  ("/${/^a|b/ & /./}/ & ~/b/", ('and', inner, (L("b"), True))),
]
for text, e in nested:
    env, f = P.make_env({}, {})
    try: p = P.Program(env, text, f)
    except P.FormError: continue
    M = D.build(e); progs += 1
    sp = lambda m: None if m is None else (m[1], m[1] + len(m[0]))
    for s in subs:
        tot += 1
        ref = (p.whole(s), sp(p.searched(s)), [sp(m) for m in p.findall(s)])
        got = (D.wholein(M, s), D.run(M, s), D.findall(M, s))
        if ref != got:
            bad += 1
            if len(ex) < 5: ex.append((text, s, "model", got, "pgraph", ref))
for x in ex: print("  ", x)
print("VERDICT %s | programs %d subjects %d mismatches %d" % (tag, progs, tot, bad))   # r137 J3: the last line is the verdict
