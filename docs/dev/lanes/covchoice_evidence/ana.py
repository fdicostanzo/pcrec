"""covchoice ana: covchoice_rule.md carried out.   python3 -I ana.py OUT RESULT [--counts] [--selftest]
prints: null, losers/winners by form, each cell (cells.tsv beside RESULT), the fact search (even ids choose, odd ids judge), the cures.
--counts: the same tables on INSTRUCTIONS and TAKEN JUMPS a byte (exact; no clock), no judgement."""
import collections, csv, itertools, math, statistics as st, sys
NAT = ('prose', 'log', 'source', 'records'); OTH = ('none', 'late', 'dense', 'near', 'freq.set', 'short'); LAY = (0, 16, 32, 48)
FORMS = ('walk', 'walk-table', 'hop', 'two-memchr', 'memchr+test', 'memchr+literal')
def p95(v): v = sorted(v); return v[math.ceil(.95 * len(v)) - 1]
def load(D, res):
    R = {r['id']: r for r in csv.DictReader(open(D + '/rows.tsv', encoding='latin-1'), delimiter='\t', quoting=3) if r['arms'] != '-'}
    for r in csv.DictReader(open(D + '/facts.tsv'), delimiter='\t'):
        if r['id'] in R: R[r['id']].update({k: v for k, v in r.items() if k not in ('id',)})
    V = collections.defaultdict(list); noisy = []; flags = 0
    for l in open(res):
        x = l.rstrip('\n').split('\t')
        if x[0] == 'ROUND':
            if float(x[2]) > .1: noisy.append((int(x[1]), float(x[2])))
            continue
        if x[0] == 'BAD': print('BAD', x); continue
        flags += x[9] != '0'; V[x[0], x[4], x[1], int(x[2])].append(tuple(map(float, x[10:14])))
    return R, V, noisy, flags
def figures(V, col):
    P = collections.defaultdict(dict)
    for (i, t, a, z), v in V.items(): P[i, t, a][z] = st.median(q[col] for q in v)
    return P, {k: st.mean(v.values()) for k, v in P.items()}
def judge(R, P, F, counts=False):
    ids = [i for i in R if R[i]['group'] == 'pop']; null = {}; void = []
    for t in NAT + OTH:
        q = [(abs(F[i, t, 'UNA2'] - F[i, t, 'UNA']), abs(F[i, t, 'UNA2'] / F[i, t, 'UNA'] - 1)) for i in ids if (i, t, 'UNA2') in F]
        a, b = p95([x[0] for x in q]), p95([x[1] for x in q]); null[t] = a
        if t in NAT and (a > .15 or b > .05): void.append(t)
        print('null %-9s 95th percentile %.3f a %s, %.1f %%%s' % (t, a, 'call' if t == 'short' else 'byte', 100 * b, '  VOID' if t in void else ''))
    bar = {t: max(null[t], .10) for t in NAT}; C = {}; pl = {}
    for i in R:
        L = []; W = []; pl[i] = 0
        for t in NAT:
            if t in void: continue
            c, u = F[i, t, 'COV'], F[i, t, 'UNA']; s = sum((P[i, t, 'COV'][z] > P[i, t, 'UNA'][z]) for z in P[i, t, 'COV']); n = len(P[i, t, 'COV'])
            if c - u > bar[t] and c / u > 1.05: L.append(t); pl[i] += s < .75 * n
            elif u - c > bar[t] and u / c > 1.05: W.append(t); pl[i] += n - s < .75 * n
        C[i] = 'LOSER' if len(L) >= 2 and len(L) > len(W) else 'WINNER' if len(W) >= 2 and len(W) > len(L) else 'EVEN'
    return C, void, bar, pl
D_ = lambda F, i, a='COV', b='UNA': st.mean(F[i, t, a] - F[i, t, b] for t in NAT)
def table(R, F, C, pl):
    print('\n%-15s %5s %5s | %6s %6s %5s | patterns: lose win even | mean COV-UNA by text (prose log source records) mean | losers mean, winners mean' % ('form', 'units', 'timed', 'losers', 'winners', 'even'))
    for f in FORMS:
        I = [i for i in R if R[i]['group'] == 'pop' and R[i]['form'] == f]; n = collections.Counter(C[i] for i in I); w = collections.Counter()
        for i in I: w[C[i]] += int(R[i]['weight'])
        g = lambda k: st.mean([D_(F, i) for i in I if C[i] == k] or [0])
        print('%-15s %5d | %6d %6d %5d | %4d %4d %4d | %s %+.2f | %+.2f %+.2f | placement-marked %d' % (f, len(I), n['LOSER'], n['WINNER'], n['EVEN'], w['LOSER'], w['WINNER'], w['EVEN'], ' '.join('%+.2f' % st.mean(F[i, t, 'COV'] - F[i, t, 'UNA'] for i in I) for t in NAT), st.mean(D_(F, i) for i in I), g('LOSER'), g('WINNER'), sum(pl[i] > 0 for i in I)))
def facts(R):
    B = {}; f = lambda r, k: float(r[k])
    for x in ('hop', 'walk', 'walk-table', 'two-memchr'): B['form=' + x] = lambda r, x=x: r['form'] == x
    B['form=walk*'] = lambda r: r['form'] in ('walk', 'walk-table'); B['form=walk*/hop'] = lambda r: r['form'] in ('walk', 'walk-table', 'hop')
    for c in (.02, .05, .1, .2, .35, .5): B['stop>=%g' % c] = lambda r, c=c: f(r, 'm_stop') >= c; B['stop<%g' % c] = lambda r, c=c: f(r, 'm_stop') < c
    for c in (.01, .02, .05, .1, .2): B['fail>=%g' % c] = lambda r, c=c: f(r, 'fail') >= c; B['fail<%g' % c] = lambda r, c=c: f(r, 'fail') < c
    B['k=1'] = lambda r: int(r['k']) == 1; B['k=2'] = lambda r: int(r['k']) == 2; B['k>=3'] = lambda r: int(r['k']) >= 3; B['k>=2'] = lambda r: int(r['k']) >= 2
    B['ctx'] = lambda r: r['ctx'] == '1'; B['no-ctx'] = lambda r: r['ctx'] == '0'; B['same'] = lambda r: r['same'] == '1'; B['not-same'] = lambda r: r['same'] == '0'
    o = dict(B)
    for (a, x), (b, y) in itertools.combinations(B.items(), 2): o[a + ' and ' + b] = lambda r, x=x, y=y: x(r) and y(r)
    return o
def score(R, F, C, I, h):
    tot = sum(D_(F, i) for i in I if C[i] == 'LOSER'); gain = -sum(D_(F, i) for i in I if C[i] == 'WINNER'); H = [i for i in I if h(R[i])]
    back = sum(D_(F, i) for i in H if C[i] == 'LOSER'); gave = -sum(D_(F, i) for i in H if C[i] == 'WINNER')
    net = [sum(F[i, t, 'COV'] - F[i, t, 'UNA'] for i in H) for t in NAT]
    return len(H), back / tot if tot else 0, gave / gain if gain else 0, net
def search(R, F, C):
    I = [i for i in R if R[i]['group'] == 'pop']; E = [i for i in I if int(i[-1], 16) % 2 == 0]; O = [i for i in I if i not in set(E)]
    S = sorted(((score(R, F, C, E, h), n, h) for n, h in facts(R).items()), key=lambda x: -sum(x[0][3])); ok = lambda s: s[1] >= 2 / 3 and s[2] <= .1 and min(s[3]) > 0
    print('\nfact search: even half %d units, odd half %d; "back" share of the losers\' loss taken back, "gave" share of the winners\' gain given away, net cycles a byte summed (prose log source records)' % (len(E), len(O)))
    good = [x for x in S if ok(x[0])]; print('facts that pass on the even half: %d' % len(good)); sep = None
    for s, n, h in (good or S)[:12]:
        q = score(R, F, C, O, h); print('  %-34s even n %3d back %.2f gave %.2f net %s | odd n %3d back %.2f gave %.2f net %s  %s' % (n, s[0], s[1], s[2], ' '.join('%+.1f' % x for x in s[3]), q[0], q[1], q[2], ' '.join('%+.1f' % x for x in q[3]), 'HOLDS' if ok(q) else 'no'))
        if good and sep is None: sep = (n, ok(q))
    print('FACT', 'none passes even on the half it was chosen on' if not good else '%s: %s on the other half' % (sep[0], 'SEPARATES' if sep[1] else 'does NOT separate'))
    return sep
def cures(R, F, C, bar):
    print('\ncures: of the units with the arm, how many are losers against UNA today and with the cure')
    for a in ('C67', 'C68', 'ASM', 'TAB', 'TA', 'NOH', 'HBR'):
        I = [i for i in R if R[i]['group'] == 'pop' and (i, 'prose', a) in F]
        if not I: continue
        G = {(i, t, x): (F[i, t, a] if x == 'COV' else F[i, t, x]) for i in I for t in NAT for x in ('COV', 'UNA')}
        lost = lambda i: (lambda L, W: L >= 2 and L > W)(sum(G[i, t, 'COV'] - G[i, t, 'UNA'] > bar[t] and G[i, t, 'COV'] / G[i, t, 'UNA'] > 1.05 for t in NAT), sum(G[i, t, 'UNA'] - G[i, t, 'COV'] > bar[t] and G[i, t, 'UNA'] / G[i, t, 'COV'] > 1.05 for t in NAT))
        for f in FORMS:
            J = [i for i in I if R[i]['form'] == f]
            worse = lambda b: sum(sum(F[i, t, a] - F[i, t, b] > bar[t] and F[i, t, a] / F[i, t, b] > 1.05 for t in NAT) >= 2 for i in J)
            made = lambda b: ' '.join('%s %d of %d' % (t, sum((i, t, a) in F and F[i, t, a] / F[i, t, b] > 1.1 for i in J), sum((i, t, a) in F for i in J)) for t in ('none', 'dense', 'near'))
            if J: print('    slower on two natural texts: than COV %d, than UNA %d; over 1.10 on made texts: than COV %s; than UNA %s' % (worse('COV'), worse('UNA'), made('COV'), made('UNA')))
            if J: print('  %s %-11s units %3d losers today %3d, with it %3d; mean cycles a byte COV %.2f %s %.2f UNA %.2f' % (a, f, len(J), sum(C[i] == 'LOSER' for i in J), sum(map(lost, J)), st.mean(F[i, t, 'COV'] for i in J for t in NAT), a, st.mean(F[i, t, a] for i in J for t in NAT), st.mean(F[i, t, 'UNA'] for i in J for t in NAT)))
def show(R, F, ids, title):
    print('\n' + title)
    for i in ids:
        A = [a for a in ('COV', 'UNA', 'C67', 'C68', 'ASM', 'TAB', 'TA', 'NOH', 'HBR', 'OFF') if (i, 'prose', a) in F]
        print('  %-11s %-34s %-10s %s' % (i, R[i]['pattern_esc'][:34], R[i]['form'], ' | '.join('%s %s' % (a, ' '.join('%.2f' % F[i, t, a] for t in NAT + ('none', 'dense') if (i, t, a) in F)) for a in A)))
def selftest():
    R = {('%x' % (4096 + n)): dict(group='pop', form='hop' if n % 4 < 2 else 'walk', weight='1', k='2', m_stop='.5', fail='.3', ctx='0', same='1', pattern_esc='x', arms='') for n in range(80)}; P = {}
    for i, r in R.items():
        for t in NAT + OTH:
            for a in ('COV', 'UNA', 'UNA2'): P[i, t, a] = {z: 2.0 + (1.0 if a == 'COV' and r['form'] == 'hop' else -.5 if a == 'COV' else .001 if a == 'UNA2' else 0) for z in LAY}
    F = {k: st.mean(v.values()) for k, v in P.items()}; C, void, bar, pl = judge(R, P, F); s = search(R, F, C)
    good = all(C[i] == ('LOSER' if r['form'] == 'hop' else 'WINNER') for i, r in R.items()) and not void and s and 'hop' in s[0] and s[1]
    for i in R: P[i, 'log', 'UNA2'] = {z: 2.4 for z in LAY}
    F = {k: st.mean(v.values()) for k, v in P.items()}; v2 = judge(R, P, F)[1]; print('SELFTEST', 'OK' if good and v2 == ['log'] else 'FAILED'); return 0 if good and v2 == ['log'] else 1
if __name__ == '__main__':
    if '--selftest' in sys.argv: sys.exit(selftest())
    D, res = sys.argv[1:3]; R, V, noisy, flags = load(D, res); print('rounds with a busy sibling thread (over 10 %)', noisy, 'lines with a shared counter or a changed answer', flags)
    if '--counts' in sys.argv:
        for col, nm in ((1, 'INSTRUCTIONS'), (2, 'TAKEN JUMPS')):
            P, F = figures(V, col); print('\n=====', nm, 'a byte (exact counts)')
            for f in FORMS:
                I = [i for i in R if R[i]['group'] == 'pop' and R[i]['form'] == f]
                print('%-15s units %3d  COV %s  UNA %s | no match COV %.2f UNA %.2f | COV more on the natural mean: %d of %d' % (f, len(I), ' '.join('%.2f' % st.mean(F[i, t, 'COV'] for i in I) for t in NAT), ' '.join('%.2f' % st.mean(F[i, t, 'UNA'] for i in I) for t in NAT), st.mean(F[i, 'none', 'COV'] for i in I if (i, 'none', 'COV') in F), st.mean(F[i, 'none', 'UNA'] for i in I if (i, 'none', 'UNA') in F), sum(D_(F, i) > .02 for i in I), len(I)))
            show(R, F, [i for i in R if R[i]['group'] != 'pop'], 'named and grouped')
        sys.exit(0)
    P, F = figures(V, 0); C, void, bar, pl = judge(R, P, F); table(R, F, C, pl); search(R, F, C); cures(R, F, C, bar); show(R, F, [i for i in R if R[i]['group'] != 'pop'], 'named and grouped: cycles a byte, prose log source records none dense')
    I = sorted((i for i in R if R[i]['group'] == 'pop'), key=lambda i: -D_(F, i)); show(R, F, I[:25], 'the 25 largest losses'); show(R, F, I[-15:], 'the 15 largest gains')
    N = [i for i in I if R[i]['form'] in ('walk', 'walk-table', 'hop')]; q = sum(C[i] == 'LOSER' for i in N); print('\nwalk, walk-table and hop: %d of %d units are losers (%.0f %%), mean COV-UNA %+.2f cycles a byte' % (q, len(N), 100 * q / len(N), st.mean(D_(F, i) for i in N)))
    n0 = [t for t in NAT if F['n0', t, 'COV'] - F['n0', t, 'UNA'] > bar[t]]; print('PREMISE \\b\\d{4}\\b slower as cover on', n0, 'HOLDS' if len(n0) >= 2 else 'FAILS')
    with open(res.replace('.out', '') + '.cells.tsv', 'w', encoding='latin-1') as f:
        f.write('id\tform\tclass\tweight\tk\tm_stop\tfail\tctx\ttext\tarm\tcycles\tmin\tmax\tins\tjumps\tmisses\tpattern_esc\n'); G = [figures(V, c)[1] for c in (1, 2, 3)]
        for (i, t, a), v in sorted(F.items()): r = R[i]; f.write('\t'.join(map(str, (i, r['form'], C[i], r['weight'], r['k'], r['m_stop'], r['fail'], r['ctx'], t, a, '%.3f' % v, '%.3f' % min(P[i, t, a].values()), '%.3f' % max(P[i, t, a].values()), *('%.4f' % g[i, t, a] for g in G), r['pattern_esc']))) + '\n')
    print('ANA', 'VOID ' + ','.join(void) if len(void) >= 2 else 'COMPLETE', 'units', len(I), 'void texts', void)
