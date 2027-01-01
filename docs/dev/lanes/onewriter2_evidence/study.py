"""onewriter2: the JIT study's five `^` patterns with the trial's text, --engine=dfa, on 200 of the study's own records and on one of them.   study.py TRIAL OUTDIR CORE"""
import sys, os, re, statistics as st, collections
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H, W + '/tests/captures']
import pop, finish_big
pop.EXE, O, CORE = sys.argv[1:4]; pop.OUT = O; pop.EXTRA = ('--engine=dfa',); pop.CHECK = False; pop.LAY = 10; pop.RUN = 'study'; os.makedirs(O)
for n, (i, flags, pat, _, text) in enumerate(r for r in finish_big.rows() if r[0] in ('log-class', 'comma-8-class', 'words-16', 'comma-8-lazy', 'syslog')):
    p = (b'(?m)' if 'm' in flags else b'') + pat; r = pop.one((n, ('', p))); assert r and 'bad' not in r, r; d = '%s/%d' % (O, n)
    q = [m for m in re.finditer(pat, text[:60000], re.M if 'm' in flags else 0)][:200]; x = sorted(q, key=lambda m: m.end() - m.start())[len(q) // 2][0]
    pop.wr(d + '/M1', [x]); pop.wr(d + '/M', [m[0] for m in q]); C = collections.defaultdict(list)
    for f in 'M1', 'M': pop.must(d + '/x0', 'check', d + '/' + f, '300', 'b', p)
    for j in range(10):
        for l in pop.must('setarch', '-R', 'taskset', '-c', CORE, d + '/x%d' % j, 'time', str(j), '25', '60000', 'M1', d + '/M1', 'M', d + '/M').splitlines():
            k, a, *v = l.split('\t'); C[k, a].append([float(z) for z in v])
    for k in ('M1', 'M'): print('%-14s %-2s %4d records, median %4d B  ' % (i, k, 1 if k == 'M1' else len(q), len(x)) + ' | '.join('%s %6.0f cycles, wrong guesses %5.2f' % (a[1:], st.median(z[0] for z in C[k, a]), st.median(z[2] for z in C[k, a])) for a, _ in pop.ARMS), flush=True)
