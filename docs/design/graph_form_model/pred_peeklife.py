"""r136: SEARCHED state counts (design_rev3.count_states, cap 5000) of host-`^` programs under the PEEK member's two
lifetimes; and whether a kept member reaches N_ACCEPT (a TENTATIVE accept by 3.4's ACCEPT table)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predmodel as D
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
progs = [("/^a|b/ & /./", AND(('rx', L("^a|b")), L("."))),
         ("/x${/^a/ & /a/}y/", ('seq', ('rx', L("x")), AND(('rx', L("^a")), L("a")), ('rx', L("y")))),
         ("/(?:${/^a|b/ & /./})+/", ('plus', AND(('rx', L("^a|b")), L(".")))),
         ("/(?:x${/^a|b/ & /./})+/", ('plus', ('seq', ('rx', L("x")), AND(('rx', L("^a|b")), L("."))))),
         ("/(?:${/b|^a/ & /.+/})+/", ('plus', AND(('rx', L("b|^a")), L(".+"))))]
tag = "PEEK_MODE=%s%s" % (D.PEEK_MODE, (" PEEK_LIFE=%s PEEK_READ=%s" % (D.PEEK_LIFE, D.PEEK_READ)) if D.PEEK_MODE == 'member' else "")
closed = 0; tent_members = 0
for nm, e in progs:
    M = D.build(e)
    n = D.count_states(M, cap=5000)
    # a tentative accept carrying ONLY span/PEEK members, mid-subject: run the closure after the program's first span
    D.SUBJ[0] = "ab"; th, cert = D.closure(M, D.step(M, D.closure(M, [(M.n.start, frozenset(), None, 0, None)], 0, 99)[0], D.P.sym("b"), 0), 1, 99)
    tent = [t for t in th if t[0] == D.ACCEPT]
    print("%s | %-26s SEARCHED states %s | after 'b' at pos 1 (n_end far): certain=%s tentative-accepts=%s" % (tag, nm, n, cert, [sorted(t[1]) for t in tent]))
    closed += isinstance(n, int) and n < 5000
    tent_members += sum(1 for t in tent if t[1])
print("VERDICT %s | programs %d closed %d (cap 5000) tentative-accepts-carrying-members %d" % (tag, len(progs), closed, tent_members))   # r137 J3
