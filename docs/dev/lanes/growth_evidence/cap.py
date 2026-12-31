"""cap.py SCRATCH > cap.txt -- the largest of each family that `--engine=dfa` takes with default limits, and what it costs gcc: whole file, without the walk (stub), and with
the entry switch (door). M instructions; seconds and peak memory of one run on a shared box. What refuses the next size stands beside it."""
import os, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H]
import cuts, pops
D = tempfile.mkdtemp(dir=sys.argv[1])
P = {'knot': lambda n: r'(a|b)*a(?:a|b){%d}' % n, 'count': lambda n: r'(?:(a{1,%d})b)*c' % n, 'fields': lambda n: r'^(?:(\w+)[,;]?){1,%d}$' % n, 'choices': lambda n: r'(a*)' + 'b(?:c|dd)' * n + '(k*)',
     'ends': lambda n: '(k*)' + pops.opt(n) + '$', 'registers': lambda n: r'(?m)^(.+)' + r'\W(.+)' * (n - 1) + '$', 'groups': lambda n: '(.*)' + ''.join('%s(.*)' % chr(97 + i % 26) for i in range(n)),
     'back by one': lambda n: r'(?:(a)' + ''.join('(?:%s' % 'bcdefghij'[i % 9] for i in range(n)) + ')*' * n + ')*!'}
def emit(p):
    r = subprocess.run([W + '/build/pcrec', '-p', 'rx', '--features', 'all', '--engine=dfa', '--warn-emit-bytes=0', '-o', '-', '--pattern', p], capture_output=True, timeout=100)
    return r.stdout.decode('latin-1') if r.returncode == 0 else None, r.stderr.decode('latin-1')[7:170].strip()
def gcc(c, o):
    open(o + '.c', 'w', encoding='latin-1').write(c); t = time.time()
    r = subprocess.run([W + '/scripts/watchdog', '-s', '120', '-m', '4g', '-S', 'growth', '-L', o + '.w', '--', 'perf', 'stat', '-x,', '-o', o + '.p', '-e', 'instructions:u', '/usr/bin/gcc', '-O2', '-w', '-I' + W + '/lib', '-c', o + '.c', '-o', o + '.o'], capture_output=True, text=True)
    m = re.search(r'peak\w*=(\S+)', open(o + '.w').read()) if os.path.exists(o + '.w') else None
    return ('%s M' % (int(re.search(r'^(\d+),', open(o + '.p').read(), re.M)[1]) // 10**6) if r.returncode == 0 else 'stopped at 120 s or 4 GB, rc %d' % r.returncode) + ' %.0f s %s' % (time.time() - t, m[1] if m else '')
def one(j):
    n, f = j; lo, hi, why = 1, 2, ''
    while hi < 20000:
        c, why = emit(f(hi))
        if c is None: break
        lo, hi = hi, hi * 2
    while hi - lo > max(1, lo // 64):
        m = (lo + hi) // 2; c, w = emit(f(m))
        if c is None: hi, why = m, w
        else: lo = m
    c, _ = emit(f(lo)); k = cuts.counts(c); o = D + '/' + n.replace(' ', '_')
    return (n, lo, *k[:6], *(gcc(cuts.change(c, g), o + '_' + g) for g in ('stub', 'one', 'door')), '%d refused: %s' % (hi, why))
print('family', 'n', 'states', 'jumps', 'registers', 'writes', 'C bytes', 'largest knot', 'without the walk', 'one function', 'entry switch', 'the next size', sep='\t')
with ThreadPoolExecutor(4) as X:
    for r in X.map(one, P.items()): print(*r, sep='\t', flush=True)
