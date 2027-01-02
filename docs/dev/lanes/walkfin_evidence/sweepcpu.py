"""walkfin: what gcc -O2 takes for the one writer's text against main's, in the compiler's own CPU seconds.   sweepcpu.py MAIN NEW OUT JOBS CC ..
The 44,958 patterns of walkutf_evidence/sweep.py (job 130), and the shapes of LARGE below, which are no lists of words. Kept: the new text has a `switch` or a jump by a table that main's has not.
Stopped at 40 s. NAMED: an error, a stop, or over 1 s and over 3 times main's time. The last lines count."""
import os, subprocess, sys, resource
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
M, N, OUT, JOBS, *CC = sys.argv[1:]
src = open(H + '/../walkutf_evidence/sweep.py').read(); sys.argv = ['x', H + '/../../../..', N, OUT, JOBS]
ns = {'__file__': H + '/../walkutf_evidence/sweep.py', '__name__': 'sweep'}; exec(src[:src.index("P = list(ways.population())")], ns); ways, lists = ns['ways'], ns['lists']; K = ns['K']
from concurrent.futures import ThreadPoolExecutor
LARGE = [(('', p.encode()), o) for o in ([], ['-e', 'utf8']) for n in (12, 30, 47, 48, 49, 80, 200, 400, 1000) for p in
         (r'^(?:\d{1,%d}[;,])*' % n, r'^(?:\d{1,%d}[;,])*$' % n, r'^(?:\d{1,%d}\b[;,]?)*' % n, r'^id=(?:\d{1,%d}[;,])*' % n, r'^(?:\d{1,%d};|[a-f]{1,%d},)*' % (n, n), r'^(?:.{1,%d}\n)*' % (5 * n), r'^(?:(\w{1,%d})[;,])*$' % n, r'(?m)^(?:\d{1,%d}[;,])+$' % n, r'^(?:\d{1,%d}[;,]\n?|x)*' % n,
          r'^(?:\d{1,%d}[;,]&.*7.*)' % n, r'^(?:\d{1,%d}[;,]|[a-z]{1,%d}\n)*' % (min(n, 47), 250))] + [(('', p.encode()), o) for o in ([], ['-e', 'utf8']) for p in
         (r'(*UCP)^\p{L}{1,3}$', r'(*UCP)^\w+$', r'(*UCP)^(?:\p{L}+[ ,])*', r'(*UCP)(?m)^\w+:\s*\w+$', r'^(?:x{2,15}\n|[^\n]{1,40}\b)*', r'^(?:a|b)*a(?:a|b){9}c', r'^(?:a|b)*a(?:a|b){10}c')]
def cpu(cc, src, f):
    open(f, 'wb').write(src); p = subprocess.Popen(['bash', '-c', 'ulimit -t 40; ulimit -v 12000000; exec %s -w -std=gnu11 -O2 -c -o %s.o %s' % (cc, f, f)], stderr=subprocess.DEVNULL); _, st, ru = os.wait4(p.pid, 0); p.returncode = st
    t = ru.ru_utime + ru.ru_stime; return t if st == 0 else 'STOP' if t > 38 else 'ERR'
way = lambda t: t.count(b'switch (') + t.count(b'goto *to[')
def text(x, k, o):
    r = subprocess.run([x, '-p', 'rx', '--features', K.feats(k) + (',bool-ops' if b'&' in k[1] and 'bool-ops' not in K.feats(k) else ''), *o, '-o', '-', *K.args(k)], capture_output=True); return r.stdout if r.returncode == 0 else None
def one(a):
    i, (k, o) = a; n, m = text(N, k, o), text(M, k, o)
    if (n is None) != (m is None): return k, o, 'main %s, new %s' % (m and 'builds', n and 'builds')
    if not n or way(n) <= way(m): return None
    f = '%s/%d.c' % (OUT, i); r = k, o, [(c, cpu(c, m, f), cpu(c, n, f)) for c in CC], n.count(b'switch ('), n.count(b'goto *to['), [b'RX_ENGINE "dfa"' in t for t in (m, n)]; open(f, 'w').close(); return r
P = list(ways.population()); Q = [(k, []) for k in P] + [((k[0].replace('u', ''), k[1]), ['-e', 'utf8']) for k in P] + list(lists(3000)) + LARGE; os.makedirs(OUT)
with ThreadPoolExecutor(int(JOBS)) as X: R = [r for r in X.map(one, enumerate(Q)) if r]
for r in R:
    if isinstance(r[2], str): print('BUILDS DIFFER', r)
T = [r for r in R if not isinstance(r[2], str)]; s = lambda v: v if isinstance(v, str) else '%.2f' % v
for i, c in enumerate(CC):
    bad = [r for r in T if isinstance(r[2][i][2], str) or r[2][i][2] > 1 and (isinstance(r[2][i][1], float) and r[2][i][2] > 3 * r[2][i][1])]
    for k, o, t, a, b, e in bad: print('NAMED', c, ' '.join(o) or 'default', k[0] or '-', '| main', s(t[i][1]), '| new', s(t[i][2]), '| switch', a, 'table', b, '| DFA main, new', e, '|', ascii(k[1].decode('latin-1'))[1:-1][:140])
    t = [r[2][i][2] for r in T if isinstance(r[2][i][2], float)]; print('%s: asked %d, with more jumps than main %d, slowest %.2f s, over 1 s %d (main %d), named %d; all together %.0f s, main %.0f s' % (c, len(Q), len(T), max(t), sum(x > 1 for x in t), sum(isinstance(r[2][i][1], str) or r[2][i][1] > 1 for r in T), len(bad), sum(t), sum(r[2][i][1] for r in T if isinstance(r[2][i][1], float))))
print('SWEEP COMPLETE')
