"""walkerfix part 4: forms for a state of many ways, on F1's family.   wide.py BASE_PCREC TRIAL_PCREC OUT   (TRIAL: wide_trial.py's two files linked with this tree's library; OUT fresh)
An arm is (name, WIDE, WIDE_N, WIDE_HUBS). Per arm: the largest N on the DFA at the default limits, gcc -O2's processor time (the lower of two runs) and the sizes at N = 20, 40, 80, 160,
instructions on family.py's two texts at N = 8, 20, 80, 160. Every arm has to give today's answer on them, and on 300 short texts from every start (CHECK)."""
import sys, os, re, json, random, struct, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import family as F
BASE, TRIAL, O = [os.path.abspath(a) for a in sys.argv[1:4]]; os.makedirs(O)
ARMS = [('today', None, 0, 0), ('unit C', 'none', 5, 0), ('table5', 'table', 5, 0), ('table9', 'table', 9, 0), ('number5', 'number', 5, 0), ('hub1', 'hub', 5, 1), ('hub4', 'hub', 5, 4), ('hub16', 'hub', 5, 16), ('hub1+table', 'hub+table', 5, 1)]
def words(n):
    if n == 8: return F.LOG8
    g = random.Random(5); w = []
    while len(w) < n:
        x = ''.join(g.choice('bcdfghklmnprst') + g.choice('aeiou') for _ in range(4))[:g.randint(4, 7)]
        if x not in w: w.append(x)
    return sorted(w)
def pat(f, n): return F.FORMS[f] % '|'.join(words(n))
def emit(arm, p, pre='rx'):
    _, wide, n, hubs = arm; env = dict(os.environ) if wide is None else dict(os.environ, WIDE=wide, WIDE_N=str(n), WIDE_HUBS=str(hubs))
    r = subprocess.run([BASE if wide is None else TRIAL, '-p', pre, '--features', 'all', '-o', '-', '--pattern', p], capture_output=True, text=True, env=env, timeout=600); return r.stdout if not r.returncode else ''
def takes(arm, p): t = emit(arm, p); return 'define RX_ENGINE "dfa"' in t and 'RX_DFA_SCAN "attempt"' in t
def largest(a):
    f, arm = a; lo, hi = 1, 100
    while hi < 6000 and takes(arm, pat(f, hi)): lo, hi = hi, hi * 2
    while hi - lo > 1:
        m = (lo + hi) // 2
        if takes(arm, pat(f, m)): lo = m
        else: hi = m
    return lo
fi, ai = {f: i for i, f in enumerate(F.FORMS)}, {a[0]: 'Z%c' % (97 + i) for i, a in enumerate(ARMS)}
def size(a):
    f, arm, n = a; t = emit(arm, pat(f, n), ai[arm[0]]); c = '%s/%d_%d_%s.c' % (O, fi[f], n, ai[arm[0]]); open(c, 'w').write(t); s = []
    for _ in range(2): r = subprocess.run(['bash', '-c', 'TIMEFORMAT=%%U; time gcc -O2 -w -c %s -o %s.o' % (c, c)], capture_output=True, text=True); s.append(float(r.stderr.split()[-1]))
    z = subprocess.run(['size', c + '.o'], capture_output=True, text=True, check=True).stdout.split('\n')[1].split()
    return dict(gcc=min(s), C=len(re.sub(r'/\*.*?\*/', '', t, flags=re.S)), code=int(z[0]), obj=int(z[0]) + int(z[1]))
def run(a):
    f, n = a; d = '%s/%d_%d' % (O, fi[f], n); os.makedirs(d); open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % v for v in ai.values()))
    subprocess.run(['gcc', '-O2', '-w', '-I' + d, H + '/ins.c', *['%s/%d_%d_%s.c.o' % (O, fi[f], n, v) for v in ai.values()], '-o', d + '/x'], check=True)
    g = random.Random(n); W = words(n); S = []
    for _ in range(300):
        x = ''.join(g.choice([g.choice(W), g.choice(W)[:g.randint(1, 5)], g.choice('aeiou \n'), '']) for _ in range(g.randint(1, 7))); S.append(x.encode())
    T = dict(F.texts(f, 8 if n == 8 else 20), CHECK=None); a = []
    last = W[n // 2].encode(); T['prose'] = T['prose'][:2600 - len(last)] + last
    for k, s in T.items(): open(d + '/' + k, 'wb').write(b''.join(struct.pack('<I', len(s)) + s for s in (S if s is None else [s]))); a += [('T' if s is None else '') + k, d + '/' + k]
    r = {}; ans = {}
    for l in subprocess.run([d + '/x', *a], capture_output=True, text=True, check=True).stdout.splitlines():
        k, v, i, h = l.split('\t'); r.setdefault(k, {})[v] = int(i); ans.setdefault(k, set()).add(h)
    return r, {k: len(v) for k, v in ans.items()}
NS = (8, 20, 40, 80, 160)
with ThreadPoolExecutor(6) as X:
    J = [(f, a) for f in F.FORMS for a in ARMS]; L = dict(zip([(f, a[0]) for f, a in J], X.map(largest, J)))
with ThreadPoolExecutor(3) as X:
    J = [(f, a, n) for f in F.FORMS for a in ARMS for n in NS]; Z = dict(zip([(f, a[0], n) for f, a, n in J], X.map(size, J)))
    J = [(f, n) for f in F.FORMS for n in (8, 20, 80, 160)]; R = dict(zip(J, X.map(run, J)))
print('answers that differ between arms:', {k: v for k, (r, v) in R.items() if set(v.values()) != {1}})
for f in F.FORMS:
    print('\n%s\n%-11s %6s | gcc s at 20 40 80 160         | C bytes at 80, code, object  | instructions letters, prose at 8 | 20 | 80 | 160' % (f, 'arm', 'most N'))
    for a in ARMS:
        q = lambda n: Z[f, a[0], n]; i = lambda n: '%6d %6d' % tuple(R[f, n][0][k][ai[a[0]]] for k in ('letters', 'prose'))
        print('%-11s %6d | %s | %7d %7d %7d | %s' % (a[0], L[f, a[0]], ' '.join('%5.2f' % q(n)['gcc'] for n in NS[1:]), q(80)['C'], q(80)['code'], q(80)['obj'], ' | '.join(map(i, (8, 20, 80, 160)))))
