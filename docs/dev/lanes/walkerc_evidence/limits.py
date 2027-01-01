"""walkerc (onewriter2's F12, for two compilers): each family's largest count that the DFA with this walker takes, today and with the new text, at the default limits; and at the smaller of the two counts
the size of the C, of the object, and gcc -O2's processor time, both texts.   limits.py BASE_PCREC NEW_PCREC SCRATCH   (SCRATCH fresh)"""
import sys, os, random, re, resource, subprocess
from concurrent.futures import ThreadPoolExecutor
P = dict(zip(('', 'S'), sys.argv[1:3])); S = sys.argv[3]; os.makedirs(S)
def words(n): R = random.Random(1); return '|'.join(sorted({''.join(R.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(R.randrange(4, 9))) for _ in range(n)}))
R2 = random.Random(2); SETS = [''.join(sorted(R2.sample('abcdefghijklmnopqrstuvwxyz', 9))) for _ in range(4000)]
F = [(p, lambda n, p=p: p % n) for p in (r'^(?:\d*[a-z]){%d}', r'^(?:[^,;\n]*[,;]){%d}', r'^(?:[^,\n]*,){%d}', r'(?m)^(?:[^,\n]*,){%d}\Z', r'^(?:[aeiou]*[xyz5]){%d}', r'^(?:a*[bcx]){%d}\b', r'^(?:[a-f]+\d){%d}$', r'^(?:[a-f]\d?){%d}$',
     r'^(?:\w+ ){%d}\w+$', r'^(?:[^,]*,){%d}$', r'^(?:[a-f]\d){%d}$', r'\G(?:[a-f]\d){%d}', r'(?m)^(?:[a-f]\d){%d}$', r'^\w{1,%d}$', r'^(?:(?:a|b)c?){1,%d}', r'^[ab]*a[ab]{%d}$', r'\G(?:\w+[,;])?(?:[a-f]\d)?{%d}')]
F += [(p % 'N words', lambda n, p=p: p % words(n)) for p in ('^.*(?:%s)', r'\G.*?(?:%s)', '^[a-z]*(?:%s)$')]      # review r453 F1
F += [('^(?:N words)$', lambda n: '^(?:%s)$' % words(n)), ('^ N different sets', lambda n: '^' + ''.join('[%s]' % s for s in SETS[:n])), ('^ N different loops', lambda n: '^' + ''.join('[^%s,]*,' % s for s in SETS[:n])),
      ('^ N times \\p{L} (utf8, ucp)', lambda n: '^' + r'\p{L}' * n)]
def emit(p, form, big=()):
    r = subprocess.run([P[form], '-p', 'rx', '--features', 'all', *big, '-o', '-', *(['-e', 'utf8', '--ucp'] if r'\p' in p else []), '--pattern', p], capture_output=True, timeout=300); return r.stdout.decode() if not r.returncode else ''
def takes(p, form): t = emit(p, form); return 'define RX_ENGINE "dfa"' in t and 'define RX_DFA_SCAN "attempt"' in t
def largest(f, form):
    lo, hi = 0, 1
    while hi < 40000 and takes(f(hi), form): lo, hi = hi, hi * 2
    while hi - lo > 1:
        m = (lo + hi) // 2
        if takes(f(m), form): lo = m
        else: hi = m
    return lo
def gcc(t, n):
    c = '%s/%s.c' % (S, n); open(c, 'w').write(t); r = subprocess.run(['bash', '-c', 'ulimit -t 200; TIMEFORMAT=%%U; time gcc -O2 -w -c %s -o %s.o' % (c, c)], capture_output=True, text=True)
    z = subprocess.run(['size', c + '.o'], capture_output=True, text=True).stdout.split('\n'); return '%7d B C, object %7s, gcc %5s s' % (len(t), sum(map(int, z[1].split()[:2])) if len(z) > 1 and z[1] else '-', r.stderr.strip().split('\n')[-1][:6])
def one(x):
    name, f = x; i = F.index(x); a, b = largest(f, ''), largest(f, 'S'); m = min(a, b)
    return '%-32s largest count today %6d, new %6d (%+5.1f %%)%s' % (name, a, b, 100 * (b - a) / a if a else 0, '' if not m else '; at %d: today %s | new %s' % (m, gcc(emit(f(m), ''), '%dt' % i), gcc(emit(f(m), 'S'), '%ds' % i)))
with ThreadPoolExecutor(4) as X:
    for l in X.map(one, F): print(l, flush=True)
