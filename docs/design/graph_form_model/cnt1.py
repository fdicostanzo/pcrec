import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfmodel as G
pat = sys.argv[1]
for label, kw in (('literal', {}), ('rev1', {'rev1': True}), ('nosub', {'subsume': False})):
    A = sorted(set(ch for ch in pat if ch.isalpha()) | set('abc') | {'#'})
    o = G.Opts(**kw); m = G.Machine(G.parse(pat), A, 'fwd', o)
    print(pat, label, G.count_states(m, A, cap=300))
