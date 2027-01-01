"""walkerfix part 2: instructions of the few-byte row's two numbers.   ins.py VARIANTS OUT [family]    (variants.sh's directory; OUT fresh)
Population: F1's family, the same caseless (a letter is two bytes), and lists of 2 to 6 words, and every pattern of walkerc's kinds.py with the walker or a group step. A pattern is run where v0 (no such row) and v42 (the widest) write different texts. The texts are arms.py's
(a walk over today's machine, from the seeds `walkerfix <pattern>`), BASE being OUT/../k. Writes OUT/ins.json, prints the sums and the movers."""
import sys, os, json, re, random, subprocess, struct, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../walkerc_evidence']
import family, arms, kinds as K
V, OUT = [os.path.abspath(a) for a in sys.argv[1:3]]; BASE = OUT + '/../k/pcrec'; os.makedirs(OUT)
NAMES = sorted(os.listdir(V)); strip = lambda t: re.sub(r'(?m)^#define \w+_ENGINE_WHY .*$', '', t)
def one(a):
    n, (k, kind, tx) = a; d = '%s/%d' % (OUT, n); pre = lambda v: 'Z' + v
    t0, t1 = (K.emit(V + '/%s/pcrec' % v, k, 'Zx') for v in ('v0', 'v42'))
    if t0 is None or t0 == t1: return None
    T = {v: K.emit(V + '/%s/pcrec' % v, k, pre(v)) for v in NAMES}; T['today'] = K.emit(BASE, k, 'Ztoday'); os.makedirs(d)
    if tx is None:
        b = K.emit(BASE, k, 'Zt'); R = random.Random('walkerfix %d' % n)
        if 'Zt_targets_' not in b: return dict(k=[k[0], k[1].decode('latin-1')], kind=kind, skip='no walker')
        c = arms.texts(arms.machine(b), R); tx = {'S': c[:300], 'T': [b'\n'.join(c[300:500])]}
    same = {}                                        # equal texts are one arm
    for v, t in T.items(): same.setdefault(t.replace('Z' + v, 'Z@').replace('Z' + v.upper(), 'Z@').replace('Z' + v, 'Z@'), []).append(v)
    for L in same.values():
        v = L[0]; open('%s/%s.c' % (d, v), 'w', encoding='latin-1').write(T[v]); subprocess.run(['gcc', '-O2', '-w', '-c', '%s/%s.c' % (d, v), '-o', '%s/%s.o' % (d, v)], check=True, timeout=600)
    open(d + '/arms.h', 'w').write(''.join('X(Z%s)\n' % L[0] for L in same.values()))
    subprocess.run(['gcc', '-O2', '-w', '-I' + d, H + '/ins.c', *['%s/%s.o' % (d, L[0]) for L in same.values()], '-o', d + '/x'], check=True, timeout=600)
    a = []
    for z, L in tx.items(): open('%s/%s' % (d, z), 'wb').write(b''.join(struct.pack('<I', len(s)) + s for s in L)); a += [z, '%s/%s' % (d, z)]
    r = {}; out = subprocess.run([d + '/x', *a], capture_output=True, text=True, check=True, timeout=600).stdout; ans = collections.defaultdict(set)
    for l in out.splitlines():
        z, v, i, h = l.split('\t'); ans[z].add(h)
        for w in next(L for L in same.values() if L[0] == v[1:]): r.setdefault(z, {})[w] = int(i)
    assert all(len(s) == 1 for s in ans.values()), (k, ans)
    body = lambda t: len(re.sub(r'/\*.*?\*/', '', t, flags=re.S))
    return dict(k=[k[0], k[1].decode('latin-1')], kind=kind, ins=r, bytes={v: body(t) for v, t in T.items()}, group=int('__groups(const' in t0))
P = [(('', family.pat(f, n).encode()), 'F1 %s %d' % (f, n), {z: [t] for z, t in family.texts(f, n).items()}) for f in family.FORMS for n in family.SIZES]
P += [(('i', family.pat(f, n).encode()), 'F1, caseless %s %d' % (f, n), {z: [t] for z, t in family.texts(f, n).items()}) for f in family.FORMS for n in family.SIZES]
P += [(('', family.FORMS[f].replace('%s', '|'.join(family.LOG8[:n])).encode()), 'F1, short lists %s %d' % (f, n), {z: [t] for z, t in family.texts(f, 8).items()}) for f in family.FORMS for n in (2, 3, 4, 5, 6)]
if 'family' not in sys.argv:
    import ident
    Q = {k: kind for k, (kind, _) in K.population().items()}
    for name, L in ident.pops():
        for k in L: Q.setdefault((k[0] + ('d' if 'd' not in k[0] else ''), k[1]), 'group step: ' + name)
    P += [(k, kind, None) for k, kind in Q.items()]
with ThreadPoolExecutor(6) as X: R = [r for r in X.map(one, enumerate(P)) if r]
json.dump(R, open(OUT + '/ins.json', 'w')); ok = [r for r in R if 'ins' in r]
print('patterns', len(P), 'texts that differ between v0 and v42:', len(R), 'not run:', [r['k'] for r in R if 'skip' in r])
print('%-26s %-8s' % ('', 'text') + ''.join('%9s' % v for v in ['today'] + NAMES))
for r in ok:
    for z, c in r['ins'].items(): print('%-26.26s %-8s' % (r['kind'] if r['kind'][:2] == 'F1' else r['k'][1], z) + ''.join('%9d' % c[v] for v in ['today'] + NAMES))
corpus = lambda r: r['kind'] in ('corpus', 'tests/mixed') and not r['group']
for name, L in (('F1', [r for r in ok if re.match(r'F1[ ,](?!.*short)', r['kind'])]), ('F1, short lists', [r for r in ok if 'short' in r['kind']]), ('corpus and tests/mixed, the walker', [r for r in ok if corpus(r)]),
                ('the other kinds', [r for r in ok if r['kind'][:2] != 'F1' and not corpus(r)])):
    print('\n%s: %d patterns; against v0, all texts of a pattern together: fewer / equal (within 0.1 %%) / more instructions; the least and the greatest quotient; C bytes; the sum' % (name, len(L)))
    for v in NAMES[1:]:
        s = lambda w: [sum(c[w] for c in r['ins'].values()) for r in L]; a, b = s(v), s('v0'); q = [x / y for x, y in zip(a, b)]
        if q: print('  %-4s %3d /%4d /%3d   %.3f %.3f   %+7d   %.4f' % (v, sum(x < .999 for x in q), sum(.999 <= x <= 1.001 for x in q), sum(x > 1.001 for x in q), min(q), max(q), sum(r['bytes'][v] - r['bytes']['v0'] for r in L), sum(a) / sum(b)))
