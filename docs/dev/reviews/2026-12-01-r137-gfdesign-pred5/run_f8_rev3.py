"""r136: design_rev3, WHOLE = wholein. r130: F8's split admission (rev 1 Part 4 :361) -- python re oracle for SEARCHED/FIND-ALL/WHOLE, and rev 1's rules
(design_rev1.py) counting the forward machine's states with `dist` carried (SEARCHED) vs absent (WHOLE)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_rev3 as D
print("== python re (the oracle), unbounded mid-path lookahead a(?=b*c)b")
rx = re.compile(r"a(?=b*c)b")
for k in (1, 2, 5, 20):
    s = "a" + "b" * k + "c"
    print("SEARCHED %-24r -> %s   (the tentative accept at end 2 resolves at %d: dist %d)" % (s, rx.search(s).span(), k + 2, k))
s = "abbcabbbbbc"
print("FIND-ALL %r -> %s" % (s, [m.span() for m in rx.finditer(s)]))
print("WHOLE a(?=b*c)b*c on 'abbbc' ->", re.fullmatch(r"a(?=b*c)b*c", "abbbc") is not None, "; on 'abbb' ->", re.fullmatch(r"a(?=b*c)b*", "abbb") is not None)
print("== rev 1's rules: the forward machine's state count (cap 400), SEARCHED (dist carried) vs WHOLE (dist absent)")
for p in ["a(?=b*c)b", "a(?=b*c)b*", "a+?(?=a*b)", "(?:a(?!b*c))*", "(?:ab?(?=b*c))+", "a(?=b{0,3}c)b"]:
    M = D.build(('rx', D.lit(p)))
    ns = D.count_states(M, cap=400, whole=False)
    nw = D.count_states(M, cap=400, whole=True)
    print("%-20s SEARCHED %-6s WHOLE %s" % (p, ns if ns is not None else "CAP", nw if nw is not None else "CAP"))
print("== answers of the same machines vs python re (SEARCHED, FIND-ALL, WHOLE) on all subjects over 'abc' to length 6")
import itertools
for p in ["a(?=b*c)b", "a(?=b*c)b*", "a+?(?=a*b)", "(?:a(?!b*c))*"]:
    M = D.build(('rx', D.lit(p))); r = re.compile(p); bad = n = 0
    for L in range(0, 7):
        for t in itertools.product("abc", repeat=L):
            s = "".join(t); n += 1
            m = r.search(s); o = m.span() if m else None
            fa = []; pos = 0
            while pos <= len(s):
                mm = r.search(s, pos)
                if not mm: break
                fa.append(mm.span()); pos = mm.end() + (1 if mm.end() == mm.start() else 0)
            if o != D.run(M, s) or fa != D.findall(M, s) or (r.fullmatch(s) is not None) != D.wholein(M, s): bad += 1
    print("%-20s subjects %d mismatches %d" % (p, n, bad))
