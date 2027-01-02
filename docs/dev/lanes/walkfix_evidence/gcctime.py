"""walkfix R-4: what gcc -O2 takes, in seconds of its own CPU time (not wall time: the box is
shared), for lists of 2 to 12 words in four alphabets, against main's text for the same pattern.
  gcctime.py OUT.tsv MAIN_PCREC NAME=PCREC ..      adds lines, skips those already there
  gcctime.py --read OUT.tsv NAME                   the cells over 3 times main's time
The words are the ones of shapes.py and two random lists; CC names the compiler, gcc by default.
A text another arm wrote too is compiled once. 6.0: stopped there."""
import sys, os, re, subprocess, hashlib, tempfile, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import shapes
LIMIT = 6
def text(pcrec, enc, p):
    r = subprocess.run([pcrec, '-p', 'rx', '--features', 'all', '-e', enc, '-o', '-', '--pattern', p], capture_output=True)
    return r.stdout if r.returncode == 0 else None
def kind(x):
    return 'refused' if x is None else 'vm' if b'RX_ENGINE "vm"' in x else 'tables' if b'goto *to[' in x else 'switch' if b'switch' in x else 'dfa'
def gcc(x, cc='gcc', opt=''):
    with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as d:
        c = d + '/a.c'; open(c, 'wb').write(x.replace(b'#include "-.h"', b''))
        q = subprocess.Popen(['bash', '-c', 'ulimit -t %d; TIMEFORMAT="%%U %%S"; time %s -O2 %s -std=gnu11 -c "$1" -o "$1.o"' % (LIMIT, cc, opt), '_', c], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        err = q.communicate()[1]; u, s = map(float, re.findall(r'^(\d+\.\d+) (\d+\.\d+)$', err, re.M)[-1])
        return min(u + s, LIMIT) if q.returncode == 0 else float(LIMIT) if u + s > LIMIT - 1 else -1
def run(out, arms):
    have = {tuple(l.split('\t')[:5]) for l in open(out)} if os.path.exists(out) else set()
    todo = [(n, a + ('' if seed is None else str(seed)), k, f, p, e) for seed in (None, 1, 2) for a, k, f, p in shapes.sweep(seed=seed) for e in ('utf8', 'byte') for n in arms]
    seen = {}
    def one(t):
        n, a, k, f, p, e = t
        if (n, a, str(k), f, e) in have: return
        x = text(arms[n], e, p); h = hashlib.sha256(x or b'').hexdigest()
        if h not in seen: seen[h] = gcc(x, os.environ.get('CC', 'gcc')) if x else -1
        return '\t'.join([n, a, str(k), f, e, kind(x), '%.2f' % seen[h], p])
    with ThreadPoolExecutor(2) as T, open(out, 'a') as g:
        for r in T.map(one, todo):
            if r: g.write(r + '\n'); g.flush()
def read(out, arm):
    D = {}
    for l in open(out):
        n, a, k, f, e, w, s, p = l.rstrip('\n').split('\t'); D[n, a, int(k), f, e] = (float(s), w, p)
    c = collections.Counter(); worst = []
    for (n, a, k, f, e), (s, w, p) in D.items():
        if n != arm: continue
        m = D['main', a, k, f, e]; c['cells'] += 1; c['no compile'] += s < 0; c['as ' + w] += 1
        if s > 3 * m[0] or s > 1: worst.append((s, m[0], w, e, a, k, p))
    print(arm, dict(c), 'over 3 times main:', len(worst), 'longest %.2f' % max(v[0] for q, v in D.items() if q[0] == arm))
    for r in sorted(worst, reverse=True): print('  %.2f against %.2f  %s %s %s %d  %s' % r)
if __name__ == '__main__':
    if sys.argv[1] == '--read': read(sys.argv[2], sys.argv[3])
    else: run(sys.argv[1], dict([('main', sys.argv[2])] + [a.split('=', 1) for a in sys.argv[3:]]))
