"""onewriter: median cycles a unit by kind of text, today / noise / the three forms, and wrong guesses.   medians.py ANA_DIR OUTDIR"""
import sys, io, contextlib, statistics as st
E, O = sys.argv[1:3]; sys.argv = ['ana.py', O]; g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open(E + '/ana.py').read(), g)
C, M, X = g['C'], g['MISS'], g['X']
for name, f in (('no state stays', lambda x: x['stay'] == 0), ('a state stays', lambda x: x['stay'] > 0)):
    for k in ('M1', 'M', 'L', 'E', 'T'):
        q = [c for c in C if c[1] == k and f(X[c[0]])]
        print('%-15s %-2s %4d cells  ' % (name, k, len(q)) + '  '.join('%s %.1f' % (a, st.median(C[c][a] for c in q)) for a in 'tulsc') + '   median of the differences s-t %+.1f, l-t %+.1f, c-s %+.1f' % (st.median(C[c]['s'] - C[c]['t'] for c in q), st.median(C[c]['l'] - C[c]['t'] for c in q), st.median(C[c]['c'] - C[c]['s'] for c in q)) + '   wrong t %.2f s %.2f' % (st.mean(min(50, M[c]['t']) for c in q), st.mean(min(50, M[c]['s']) for c in q)))
