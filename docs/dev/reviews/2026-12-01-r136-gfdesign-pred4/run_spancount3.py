"""r136: design_rev3, answers hash uses the rev 3 WHOLE build (wholein). r134 (copy of r130 run_spancount.py on design_rev2): state counts of `&` programs under rev 1's "span-pending | any | kept" (RES_MODE=rev1) vs r125's span-first
arm that kills a pol=in span thread whose checker is dead (RES_MODE=rev1die); answers compared on all subjects."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_rev3 as D
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
progs = [("/[a-z]+/ & /b.*/", AND(('rx', L("[a-z]+")), L("b.*"))),
         ("/[a-z]+/ & /.*x.*/", AND(('rx', L("[a-z]+")), L(".*x.*"))),
         ("/\\d+/ & ~/7\\d*/", AND(('rx', L("\\d+")), L("7\\d*"), True)),
         ("/(?:[a-z]+,)+/ & /a[a-z,]*/", AND(('rx', L("(?:[a-z]+,)+")), L("a[a-z,]*"))),
         ("/.*/ & /a.{3}/", AND(('rx', L(".*")), L("a.{3}")))]
for nm, e in progs:
    M = D.build(e)
    print("RES_MODE=%-8s %-28s SEARCHED states %s" % (D.RES_MODE, nm, D.count_states(M, cap=5000)))
# answers on every subject over "abx,7" to length 5 (SEARCHED, FIND-ALL, WHOLE), printed for the cross-arm diff
import hashlib
for nm, e in progs:
    M = D.build(e); h = hashlib.sha256(); n = 0
    for Ln in range(0, 6):
        for t in itertools.product("abx,7", repeat=Ln):
            s = "".join(t); n += 1
            h.update(repr((D.run(M, s), D.findall(M, s), D.wholein(M, s))).encode())
    print("RES_MODE=%-8s %-28s answers over %d subjects sha256 %s" % (D.RES_MODE, nm, n, h.hexdigest()[:16]))
