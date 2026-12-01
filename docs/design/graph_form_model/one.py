import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfmodel as G
pat, subj, frm = sys.argv[1], sys.argv[2], int(sys.argv[3])
kw = {}
for a in sys.argv[4:]:
    k, v = a.split('='); kw[k] = {'True': True, 'False': False}.get(v, v)
o = G.Opts(**kw)
A = sorted(set(subj) | set(ch for ch in pat if ch.isalpha()) | {'#'})
ast = G.parse(pat)
f = G.Machine(ast, A, 'fwd', o); r = G.Machine(ast, A, 'rev', o)
print(G.model_search(f, r, subj, frm, o), 'admitted=', f.admitted)
