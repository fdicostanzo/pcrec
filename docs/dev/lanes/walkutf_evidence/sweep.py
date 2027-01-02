"""walkutf, ruling R-4 (c): gcc -O2 on the walks that STAY on row `switch`, against main (K294).   sweep.py MAIN NEW OUT JOBS [EVERY]
Population: ways.population() (the corpora, the 703 and made-up shapes) as it stands and with -e utf8, and 3,000 random lists of two to five words, most with a
second `^` branch, half with -e utf8. Kept: the new text has a step written as `switch` that main's has not. Limit 6 s, as in the critic's runs. Named: a hang, an error, or over 3 times main's
time and over 1 s. The last line counts."""
import os, random, subprocess, sys, time
E = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [E]; sys.dont_write_bytecode = True
import ways, kinds as K
from concurrent.futures import ThreadPoolExecutor
M, N, OUT, JOBS = sys.argv[1:5]; EVERY = int(sys.argv[5]) if len(sys.argv) > 5 else 1
WORDS = 'ju en DELETE warning z9 error failed panic timeout refused foo bar beta gamma POST GET x1 jan jul denied abort eega'.split()
def lists(n):
    R = random.Random(294)
    for _ in range(n):
        g = R.choice(('(?:', '(', '(?i:')); p = R.choice(('^.*?', '^.*', '^[^,]*', '^[a-z]*', '(?m)^.*', r'^\w*', r'\G.*?')) + g + '|'.join(R.sample(WORDS, R.randint(2, 5))) + ')'
        p += R.choice((r'\z', '$', '', r'\b', '[^,]*$', '(?:$|,)')) + R.choice(('', '|^(?:%s)' % '|'.join(R.sample(WORDS, R.randint(1, 4))), '|^(?:%s)' % R.choice(WORDS)))
        yield ('', p.encode()), R.choice(([], ['-e', 'utf8']))
def text(exe, k, o):
    r = K.emit(exe, k, 'rx', o)
    return r and r.encode('latin-1')
def gcc(src, f):
    with open(f, 'wb') as h: h.write(src)
    t = time.time()
    try: r = subprocess.run(['timeout', '-k', '1', '6', 'gcc', '-w', '-std=gnu11', '-O2', '-c', '-o', f + '.o', f], capture_output=True)
    finally: dt = time.time() - t
    return 'HANG' if r.returncode == 124 else 'ERR' if r.returncode else dt
def one(a):
    i, (k, o) = a
    n = text(N, k, o)
    if not n or n.count(b'switch (') < 1: return None
    m = text(M, k, o)
    if not m or n.count(b'switch (') <= m.count(b'switch ('): return None
    f = '%s/%d.c' % (OUT, i)
    a, b = gcc(m, f), gcc(n, f)
    os.unlink(f); os.path.exists(f + '.o') and os.unlink(f + '.o')
    return k, o, a, b, n.count(b'switch (')
P = list(ways.population()); JOBS_N = int(JOBS)
Q = ([(k, []) for k in P] + [((k[0].replace('u', ''), k[1]), ['-e', 'utf8']) for k in P] + list(lists(3000)))[::EVERY]
os.makedirs(OUT, exist_ok=True)
with ThreadPoolExecutor(JOBS_N) as X: R = [r for r in X.map(one, enumerate(Q)) if r]
bad = [r for r in R if isinstance(r[3], str) or (isinstance(r[2], float) and r[3] > 1 and r[3] > 3 * r[2])]
for k, o, a, b, s in bad: print('NAMED', ' '.join(o) or 'default', k[0] or '-', '| main', a if isinstance(a, str) else '%.2f' % a, '| new', b if isinstance(b, str) else '%.2f' % b, '| switch', s, '|', ascii(k[1].decode('latin-1'))[1:-1][:300])
t = sorted(r[3] for r in R if isinstance(r[3], float))
print('asked %d, on row switch %d, slowest %s s, hangs %d, errors %d, over three times main %d' % (len(Q), len(R), '%.2f' % t[-1] if t else '-', sum(r[3] == 'HANG' for r in R), sum(r[3] == 'ERR' for r in R), sum(isinstance(r[3], float) for r in bad)))
print('SWEEP COMPLETE', len(Q))
