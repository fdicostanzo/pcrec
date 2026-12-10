"""r136: design_rev3, WHOLE = the rev 3 WHOLE build (wholein). r130: smallest witness for rev 1's forward subsumption ("WHATEVER their dist", :262) under a WHOLE evaluation
that keeps the accept whose end is n (r125's wholerun shape). Arms: SUBRULE=rev1 vs rev0 (equal dist), python re."""
import os, sys, re, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_rev3 as D
atoms = ["a", "b", "a?", "b?", "(?!a)", "(?!b)", "(?!ab)", "(?!ba)", "(?=a)", "(?=ab)", "a*", "(?:a|ab)", "(?:ab|a)"]
found = []
for n in (2, 3):
    for parts in itertools.product(atoms, repeat=n):
        p = "".join(parts)
        if "(?" not in p: continue
        try: r = re.compile(p); M = D.build(('rx', D.lit(p)))
        except Exception: continue
        for L in range(0, 5):
            for t in itertools.product("ab", repeat=L):
                s = "".join(t)
                if (r.fullmatch(s) is not None) != D.wholein(M, s):
                    found.append((len(p), p, s, r.fullmatch(s) is not None)); break
            if found and found[-1][1] == p: break
    if found: break
found.sort()
for f in found[:5]: print("SUBRULE=%s WHOLE mismatch: pattern %r subject %r python re fullmatch %s, rev 1 rules %s" % (D.SUBRULE, f[1], f[2], f[3], not f[3]))
print("SUBRULE=%s: %d mismatching patterns" % (D.SUBRULE, len(found)))
