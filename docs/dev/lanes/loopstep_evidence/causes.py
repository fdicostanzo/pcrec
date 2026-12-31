"""loopstep causes: python3 -B causes.py OUT gcc|clang WORK   for every LOSS of the direct-call run: taken jumps, instructions and wrong guesses a byte, today -> form (cnt.c),
and the figure in each of the four code shifts (layout % 4), so a loss that comes and goes with the place of the code is seen as one. Short texts are counted uncut."""
import contextlib, io, os, re, statistics as st, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); out, cc, w = sys.argv[1:4]; sys.argv = ['r', out, cc, 'direct']; g = {'__file__': H + '/read.py', '__name__': 'r'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(H + '/read.py').read(), g)
os.makedirs(w, exist_ok=True); run = lambda *a: subprocess.run(a, capture_output=True, text=True, check=True).stdout; run('gcc', '-O2', '-w', '-o', w + '/cnt', H + '/cnt.c', '-ldl')
def count(i, a, t):
    so = f'{w}/{cc}.{i}.{a}.so'
    if not os.path.exists(so):
        d = f'{out}/{cc}/{i}/'; f = lambda s: re.sub(r'\b%s_' % a.upper(), 'RX_', re.sub(r'\b%s_' % a, 'rx_', s)); q = f'{w}/{cc}.{i}.{a}'; os.makedirs(q, exist_ok=True)
        open(q + '/rx.h', 'w').write(f(open(d + a + '.h').read())); open(q + '/rx.c', 'w').write(f(open(d + a + '.c').read()).replace('"%s.h"' % a, '"rx.h"')); run(cc, '-O2', '-w', '-shared', '-fPIC', '-o', so, q + '/rx.c')
    x = run('taskset', '-c', '6', w + '/cnt', so, f'{out}/{cc}/{i}/{t}.txt').split('\t'); return [int(v) / int(x[1]) for v in x[3:6]]
n = 0
for (i, t) in sorted(g['D']):
    for a in g['D'][i, t]:
        if a in ('ta', 'tb') or t == 'fox': continue
        o, new, e, z, same, v = g['cell'](i, t, a)
        if not v.startswith('LOSS'): continue
        p, q = count(i, 'ta', t), count(i, a, t); d = g['D'][i, t]; n += 1; sh = ' '.join('%.2f/%.2f' % (st.median(d['ta'][j] for j in d['ta'] if j % 4 == k), st.median(d[a][j] for j in d[a] if j % 4 == k)) for k in range(4))
        print(a, i, t, '%.2f%+.2f' % (o, e), v, '| jumps %.2f -> %.2f  instr %.2f -> %.2f  wrong %.3f -> %.3f | by shift %s |' % (p[0], q[0], p[1], q[1], p[2], q[2], sh), g['U'][i]['pattern_esc'][:40])
print('causes.py', cc, 'COMPLETE losses', n)
