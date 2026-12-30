"""sweep.py SET LO HI OUT BASE NEW: each input on two compilers; what moved, and what is an internal error.

SET: ship (the critic's 1,320 inputs of review r432, for the shipped limits), big (random units repeated up to and past
the shipped limits), fz (short random patterns, for two compilers BUILT with lowered limits, limits.txt beside this).
Environment: P processes (8); ALLK=1 also runs every size refusal of NEW at each explicit --unroll=K.
OUT.d holds the outputs, overwritten. A compile's entry has its stamps after the hash.
"""
import collections
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

which, lo, hi, outf, B, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
T = outf + '.d'
os.makedirs(T, exist_ok=True)
PROCS = int(os.environ.get('P', '8'))
ALLK = os.environ.get('ALLK') == '1'


def run(b, p, o):
    out = '%s/%d_%d.c' % (T, os.getpid(), threading.get_ident())
    try:
        r = subprocess.run(['timeout', '60', b, '-p', 'rx', '-o', out, '--features', 'all', *o, '--pattern', p],
                           capture_output=True, timeout=70)
    except subprocess.TimeoutExpired:
        return ['TO', '']
    e = r.stderr.decode('utf8', 'replace')
    if r.returncode == 0:
        with open(out, 'rb') as f:
            c = f.read()
        st = [b'%s=%s' % m for m in re.findall(rb'#define RX_(ENGINE_SEL|VM_PREFILTER|UNROLL_K|UNROLL_K_WHY) (.*)', c)]
        return ['ok', hashlib.md5(c).hexdigest()[:12], b' '.join(st).decode()]
    if 'internal error' in e:
        return ['INTERNAL', e.strip()[:300]]
    return ['rc%d' % r.returncode, e.strip().split('\n')[-1][:400]]


U = ['(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}', '(a){5,}((a)|ab){4}[^a]{4,20}', '((a)|ab){4}[^a]{4,20}',
     '(a){5,}[ab][ab][^a]{4,40}', '(a){3,}((a)|ab){2}[ab][^a]{4,60}', r'(\w+\s){3}((a)|ab){4}(?:ab){3}(\s+){2}']
TL = ['c$', '$', r'\Z', '(x)$']
O5 = [[], ['-i'], ['-e', 'utf8'], ['--tune=-2'], ['--tune=2']]
SHIP = [(U[u] * n + TL[t], O5[o]) for u in range(6) for t in range(4) for o in range(5)
        for n in (30, 50, 60, 66, 72, 80, 90, 100, 120, 150, 200)]
AT = ['a', 'b', 'c', '[ab]', r'\d', r'\s+', r'(\s+){2}', '(a)', '(a|bb)', '(?:x(a|bb)y){3}', '(?:a(b)c){3}',
      '(?:a(b)c){2,9}', '(a){5,}', '(?:ab){3}', '(a*)b', '((a)|ab){4}', r'\b', '(?=ab)', '(?<=a)', '(?!c)',
      r'(\w+\s){3}', '[^a]{4,20}', r'(\d{3}){2}', '((a)|ab){0,12}', '(?:(a)|b){9}', '[ab]*a[ab]{9}', '(?>a+)b',
      '(foo|bar|bazz|quux)']
TAIL = ['$', '$', '', r'\Z', '(?=$)', 'c$', '(x)$']
OP = [[]] * 6 + [['--tune=-2'], ['--tune=-1'], ['--tune=2'], ['-i'], ['--size-cap=refuse'], ['-fno-prefilter'],
                 ['--engine=vm'], ['-e', 'utf8'], ['--unroll=2'], ['-fno-size-term'], ['--no-captures'],
                 ['-fprefilter'], ['-fno-prefilter-collapse']]


def fz(i):
    R = random.Random('k285b%d' % i)
    p = ''.join(R.choice(AT) for _ in range(R.randint(1, 5)))
    if R.random() < .6:
        p = p * R.choice([1, 2, 3, 4, 6, 10])
    return p + R.choice(TAIL), R.choice(OP)


def big(i):
    R = random.Random('big%d' % i)
    p = ''.join(R.choice(AT) for _ in range(R.randint(2, 5)))
    return p * R.choice([20, 40, 60, 80, 100, 130, 170, 220, 300, 400]) + R.choice(TAIL), R.choice(OP)


def job(i):
    p, o = {'ship': SHIP.__getitem__, 'fz': fz, 'big': big}[which](i)
    b, s = run(B, p, o), run(N, p, o)
    d = dict(i=i, p=p, o=o, b=b, s=s)
    if (s[0] == 'rc1' and 'pattern too' in s[1] and not any(x.startswith('--unroll') for x in o)
            and (ALLK or b[0] == 'INTERNAL')):
        d['k'] = {k: run(N, p, o + ['--unroll=%d' % k])[0] for k in (1, 2, 3, 4, 6, 8)}
    return d


C, ex = collections.Counter(), {}
if which == 'ship':
    hi = min(hi, len(SHIP))
with ThreadPoolExecutor(PROCS) as e, open(outf, 'w') as f:
    for d in e.map(job, range(lo, hi)):
        f.write(json.dumps(d) + '\n')
        k = (d['b'][0], d['s'][0], 'same' if d['b'] == d['s'] else 'diff')
        C[k] += 1
        ex.setdefault(k, (d['i'], d['o'], d['s'][1][:90]))
        if 'ok' in d.get('k', {}).values():
            C['a factor fits, ' + ('advised' if 'try --unroll' in d['s'][1] else 'NOT advised')] += 1
for k, v in C.most_common():
    print(k, v, ex.get(k, ''))
print('SWEEP DONE', hi - lo)
