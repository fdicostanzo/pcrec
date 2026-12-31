"""instr.py SCRATCH > instr.txt -- user instructions a match (find-all, gcc -O2, musttail on) of each form; counts, not times. Texts and patterns: gccwork's forms.py (the 28, knots, counts)."""
import os, re, statistics, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); S = sys.argv[1]
sys.argv = [sys.argv[0], S, '/dev/null']; sys.path[:0] = [H, H + '/../gccwork_evidence']
import cuts, forms
FORMS = ['one', 'door', 'tail', 'tailm', 'parts', 'parts:16', 'parts:4']; D = tempfile.mkdtemp(dir=S)
def one(row):
    n, p, t = row; d = D + '/' + n; os.makedirs(d); open(d + '/t', 'wb').write(t); out = []
    c = subprocess.run([W + '/build/pcrec', '-p', 'rx', '--features', 'all', '--engine=dfa', '--warn-emit-bytes=0', '-o', '-', '--pattern', p], capture_output=True).stdout.decode('latin-1')
    for f in FORMS:
        x = d + '/' + f.replace(':', ''); open(x + '.c', 'w', encoding='latin-1').write(cuts.change(c, f))
        r = subprocess.run([W + '/scripts/watchdog', '-s', '120', '-m', '4g', '-S', 'growth', '--', 'gcc', '-O2', '-w', '-DMUST', '-DNG=%d' % (len(re.findall(rb'(?<!\\)\((?!\?)', p)) + 9), '-I' + W + '/lib', x + '.c', H + '/../gccwork_evidence/drv.c', '-o', x], capture_output=True, text=True)
        assert not r.returncode, (n, f, r.stderr[-300:]); out.append(subprocess.run([x, d + '/t'], capture_output=True, text=True, timeout=100).stdout.split())
    return n, cuts.counts(c), out
print('pattern', 'states', 'registers', 'parts', 'matches', *FORMS, 'groups', sep='\t'); R = []
with ThreadPoolExecutor(4) as X:
    for n, k, o in X.map(one, forms.patterns()):
        m = int(o[0][0]); v = [int(x[1]) / max(m, 1) for x in o]; R.append((n, v))
        print(n, k[0], k[2], k[7], m, *('%.0f' % x for x in v), 'equal' if len({(x[0], x[2]) for x in o}) == 1 else 'DIFFER', sep='\t', flush=True)
for i, f in enumerate(FORMS[1:], 1):
    q = sorted((v[i] / v[0], n) for n, v in R[:28]); print('# %s against one function, the 28: middle %.2f, least %.2f, most %.2f (%s)' % (f, statistics.median(x for x, _ in q), q[0][0], *q[-1]))
