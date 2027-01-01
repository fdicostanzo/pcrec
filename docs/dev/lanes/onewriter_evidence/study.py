"""onewriter: the JIT study's five `^` patterns with the forms the COMPILER writes (trial.diff), --engine=dfa, on the study's own records.   study.py PCREC_TRIAL OUTDIR"""
import sys, os, re, subprocess, statistics as st, collections
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H, W + '/tests/captures']
import pop, finish_big
pop.EXE, O = sys.argv[1:3]; pop.OUT = O; os.makedirs(O)
for n, (i, flags, pat, _, text) in enumerate(r for r in finish_big.rows() if r[0] in ('log-class', 'comma-8-class', 'words-16', 'comma-8-lazy', 'syslog')):
    p = (b'(?m)' if 'm' in flags else b'') + pat; r = pop.one((n, ('', p), ('--engine=dfa',))); assert r and 'bad' not in r, r; d = '%s/%d' % (O, n)
    q = [m for m in re.finditer(pat, text[:60000], re.M if 'm' in flags else 0)]; x = sorted(q[:200], key=lambda m: m.end() - m.start())[min(len(q), 200) // 2][0]
    pop.wr(d + '/M1', [x]); pop.wr(d + '/M', [m[0] for m in q[:2000]]); C = collections.defaultdict(list)
    for f in 'M1', 'M': pop.must(d + '/x0', 'check', d + '/' + f)
    for j in range(5):
        for l in subprocess.run(['setarch', '-R', 'taskset', '-c', '4', d + '/x%d' % j, 'time', str(j), '25', '60000', 'M1', d + '/M1', 'M', d + '/M'], capture_output=True, text=True, check=True).stdout.splitlines():
            k, a, *v = l.split('\t'); C[k, a].append([float(z) for z in v])
    for k in ('M1', 'M'): print('%-14s %-2s %4d B  ' % (i, k, len(x)) + ' | '.join('%s %6.0f cyc, wrong %5.2f' % (a[1:], st.median(z[0] for z in C[k, a]), st.median(z[2] for z in C[k, a])) for a, _ in pop.ARMS))
