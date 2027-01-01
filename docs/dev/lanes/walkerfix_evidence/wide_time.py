"""walkerfix R-13: cycles of a state of many ways in four texts, by WIDE_RULE.md.
   wide_time.py build OUT MAIN_PCREC UNITC_PCREC TRIAL_PCREC [CC]     wide_time.py time OUT CORE SECONDS     wide_time.py verdict OUT"""
import sys, os, re, json, glob, random, subprocess, time, collections, statistics as st
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H + '/../walkerc_evidence', H]
LAY, ROUNDS, NS = 20, 30, 400000
ARMS = {'Zt': 'main', 'Zu': 'main again', 'Zc': 'unit C', 'Zd': 'unit C again', 'Zl': 'table', 'Zn': 'number'}
def patterns():
    import family as F
    for f in F.FORMS:
        for n in F.SIZES: yield 'list', ('', F.pat(f, n).encode()), '%s %d' % (f, n), (f, n)
    yield 'list', ('i', F.pat('^.*(..)', 20).encode()), '^.*(..) 20 caseless', ('^.*(..)', 20)
    for fl, p in (('', r'(?m:^)(?:.*&.*ERROR.*&~.*healthcheck.*)(?m:$)'), ('u', r'^\p{L}+'), ('', r'(?m:^)(?:.*&.*ERROR.*&~.*(?:retry|timeout).*)(?m:$)'), ('u', r'^.{2,4}$')): yield 'loser', (fl, p.encode()), p[:46], None
def sections(letters, n, size):
    """n different pieces of this tree's own prose, as family.py's"""
    t = ''.join(open(f, encoding='utf-8').read().lower() for f in sorted(glob.glob(W + '/docs/spec/*.md'))); t = ''.join(c for c in t if 'a' <= c <= 'z' or not letters and c in ' ,.:-0123456789')
    return [t[i * size:(i + 1) * size] for i in range(n)]
def texts(fam, k, base):
    import arms, family as F
    R = random.Random('walkerfix R-13 %r' % (k,)); m = arms.machine(base); S = [s for s in arms.texts(m, R) + arms.texts(m, R) if s][:1024]
    if not fam: return {'S': S, 'W1': [(b'thequickbrown' * 200)[:2600]], 'W3': [s.encode() for s in sections(k[0] == 'u', 64, 2600)]}
    f, n = fam; a = F.texts(f, n); ws = F.words(n)
    return {'S': S, 'W1': [a['letters']], 'W2': [a['prose']], 'W3': [(s[:2600 - len(w)] + w).encode() for s, w in ((s, R.choice(ws)) for s in sections(f[1] == '[', 64, 2600))]}
def build(O, main, unitc, trial, cc='gcc'):
    import arms, kinds as K
    os.makedirs(O); run = arms.must; arms.must = lambda *a, t=600: run(*[cc if z == 'gcc' and re.search(r'/Z\w\.c$', ' '.join(a).split(' -o ')[0]) else z for z in a], t=t)     # the arms only; the driver is gcc's
    def one(a):
        i, (kind, k, name, fam) = a; d = '%s/%d' % (O, i); os.makedirs(d)
        def tr(w, pre): os.environ['WIDE_N'] = '5'; r = subprocess.run([trial, '-p', pre, '--features', K.feats(k), '-o', '-', *K.args(k)], capture_output=True, env=dict(os.environ, WIDE=w)); return r.stdout.decode('latin-1')
        T = {'Zt': K.emit(main, k, 'Zt'), 'Zu': K.emit(main, k, 'Zu'), 'Zc': K.emit(unitc, k, 'Zc'), 'Zd': K.emit(unitc, k, 'Zd'), 'Zl': tr('table', 'Zl'), 'Zn': tr('number', 'Zn')}
        assert all('DFA_SCAN "attempt"' in t for t in T.values()) and 'const to[' in T['Zl'] and 'switch (next)' in T['Zn'] and tr('none', 'Zc') == T['Zc'], name
        arms.build(d, T, 'R13', LAY); c = texts(fam, k, T['Zt']); q = {}
        for z, L in c.items(): arms.wr('%s/%s' % (d, z), L); q[z] = sum(map(len, L)) / len(L); arms.ask(d, '%s/%s' % (d, z), 3, k, b'-')     # every arm gives main's answer
        return dict(i=i, kind=kind, name=name, len=q)
    with ThreadPoolExecutor(7) as X: L = list(X.map(one, enumerate(patterns())))
    json.dump(L, open(O + '/pop.json', 'w')); print(cc, len(L), 'patterns', sum(len(x['len']) for x in L), 'cells')
def timeit(O, core, limit):
    L = json.load(open(O + '/pop.json')); t0 = time.time(); w = open(O + '/raw.tsv', 'w'); print('load', os.getloadavg(), flush=True)
    for j in range(LAY):
        for x in L:
            a = [q for z in x['len'] for q in (z, '%s/%d/%s' % (O, x['i'], z))]
            r = subprocess.run(['setarch', '-R', 'taskset', '-c', core, '%s/%d/x%d' % (O, x['i'], j), 'time', str(j), str(ROUNDS), str(NS), *a], capture_output=True, text=True, check=True, timeout=300)
            for l in r.stdout.splitlines(): w.write('%d\t%s\t%d\n' % (x['i'], l, j))
        w.flush(); el = time.time() - t0
        if j + 1 < LAY and el + el / (j + 1) > float(limit): print('stopped by the limit'); break
    print('placements', j + 1, 'load', os.getloadavg(), '%.0f s' % (time.time() - t0))
def verdict(O):
    X = {x['i']: x for x in json.load(open(O + '/pop.json'))}; raw = collections.defaultdict(list)
    for l in open(O + '/raw.tsv'): i, z, arm, cyc, ins, wrong, ns, j = l.rstrip('\n').split('\t'); raw[int(i), z, arm].append([float(cyc), float(ins), float(wrong)])
    med = lambda i, z, a, c=0: st.median(r[c] for r in raw[i, z, a]); cells = [(i, z) for i in X for z in X[i]['len']]
    print('cycles a call; noise: the larger of the two twins\' distances; wrong: wrong guesses a call, main / unit C / table / number\n%-50s %-3s %6s %9s %9s %9s %9s %7s   %s' % ('pattern', 'txt', 'bytes', 'main', 'unit C', 'table', 'number', 'noise', 'wrong'))
    tally = collections.Counter(); N = {}
    for i, z in cells:
        c = {a: med(i, z, a) for a in ARMS}; N[i, z] = noise = max(abs(c['Zt'] - c['Zu']), abs(c['Zc'] - c['Zd'])); s = ''
        for a in ('Zc', 'Zl', 'Zn'):
            d = c[a] - c['Zt']; v = 'worse' if d > max(.02 * c['Zt'], 3 * noise, 1) else 'better' if -d > max(.02 * c['Zt'], 3 * noise, 1) else 'same'; tally[X[i]['kind'], ARMS[a], 'S' if z == 'S' else 'long', v] += 1; s += {'worse': '-', 'better': '+', 'same': '='}[v]
        print('%-50s %-3s %6.0f %9.1f %9.1f %9.1f %9.1f %7.1f %s %s' % (X[i]['name'], z, X[i]['len'][z], c['Zt'], c['Zc'], c['Zl'], c['Zn'], noise, s, ' / '.join('%.1f' % med(i, z, a, 2) for a in ('Zt', 'Zc', 'Zl', 'Zn'))))
    print('\nagainst main, cells better / same / worse')
    for kind in ('list', 'loser'):
        for a in ('unit C', 'table', 'number'): print('  %-6s %-7s' % (kind, a), '   '.join('%s: %d / %d / %d' % (t, *[tally[kind, a, t, v] for v in ('better', 'same', 'worse')]) for t in ('long', 'S')))
    print('\nthe lists, median of the quotients (least, greatest)')
    for a, b in (('Zc', 'Zt'), ('Zl', 'Zt'), ('Zn', 'Zt'), ('Zl', 'Zc'), ('Zn', 'Zc'), ('Zn', 'Zl')):
        out = []
        for zs in (('W1', 'W2', 'W3'), ('W3',), ('S',)): q = sorted(med(i, z, a) / med(i, z, b) for i, z in cells if X[i]['kind'] == 'list' and z in zs); out.append('%s %.3f (%.2f, %.2f)' % ('+'.join(zs), st.median(q), q[0], q[-1]))
        print('  %-7s over %-7s' % (ARMS[a], ARMS[b]), '   '.join(out))
    q = {z: st.median(med(i, z2, 'Zn') / med(i, z2, 'Zl') for i, z2 in cells if X[i]['kind'] == 'list' and z2 in z) for z in (('W1', 'W2', 'W3'), ('W3',))}; f = q[('W1', 'W2', 'W3')], q[('W3',)]
    print('\nCHOICE: number / table on the long texts %.3f, on W3 alone %.3f: %s' % (*f, 'number' if f[1] <= 1.10 else 'table'))
    for a in ('Zl', 'Zn'): print('  %s needs a guard for:' % ARMS[a], [(X[i]['name'], z, '%.1f to %.1f' % (med(i, z, 'Zc'), med(i, z, a))) for i, z in cells if X[i]['kind'] == 'loser' and med(i, z, a) > 1.02 * med(i, z, 'Zc') + max(1, 3 * N[i, z])])
if __name__ == '__main__': {'build': build, 'time': timeit, 'verdict': verdict}[sys.argv[1]](*sys.argv[2:])
