"""python3 -I verdict3.py TIMES.out fresh3.tsv | --selftest: the FROZEN reading of docs/dev/lanes/r67time_rule.md.
TIMES lines as loopwhy's ptime.py writes them: `s:ID ARM ROUND text units matches hash repeats flags cy ins jumps misses ns`,
cy a byte (a call for `short`). Arms O (today), N (the kit's branch), O2 (O built again, the null).
Last line: VERDICT c=HOLDS|FAILS|VOID table=HOLDS|FAILS|VOID."""
import collections, math, sys

NAT = ('prose', 'log', 'source', 'records')
MADE = ('none', 'late', 'dense', 'near', 'freq')
STRATA = (('c', ('c1', 'c2', 'c3', 'c4')), ('table', ('table',)), ('five', ('five',)))


def g(x):
    return math.exp(sum(map(math.log, x)) / len(x)) if x else float('nan')


def judge(lines, pats):
    """pats: id -> (stratum, pattern)"""
    V = collections.defaultdict(lambda: collections.defaultdict(list))
    H = collections.defaultdict(set)
    flag = 0
    for l in lines:
        i, a, k, t, _, m, h, _, fl, cy = l.rstrip('\n').split('\t')[:10]
        i, t = i.split(':')[-1], t.replace('.set', '')
        H[i, t].add((m, h))
        flag |= int(fl)
        V[i, t, a][int(k) // 4 % 4].append(float(cy))
    if flag & 1:
        return ['VERDICT VOID a counter was shared']
    if any(len(v) != 4 or any(len(r) != 4 for r in v.values()) for v in V.values()):
        return ['VERDICT VOID a placement or a round is missing']
    if {i for i, _, _ in V} != set(pats):
        return ['VERDICT VOID the patterns timed are not the patterns listed (%d of %d)' % (len({i for i, _, _ in V}), len(pats))]
    if any(set(a for i2, t2, a in V if (i2, t2) == k) != {'O', 'N', 'O2'} for k in H):
        return ['VERDICT VOID an arm is missing']
    if any(len(h) > 1 for h in H.values()):
        return ['VERDICT FAILS both: the arms give different matches ' + ' '.join('%s/%s' % k for k, h in H.items() if len(h) > 1)]
    M = {k: sum(min(r) for r in v.values()) / 4 for k, v in V.items()}
    out, res = [], {}
    for s, strata in STRATA:
        I = sorted(i for i in pats if pats[i][0] in strata)
        if not I:
            res[s] = 'VOID'
            continue
        c = [(i, t) for i in I for t in NAT + MADE if (i, t, 'O') in M]
        r = {(i, t): M[i, t, 'N'] / M[i, t, 'O'] for i, t in c}
        r2 = {(i, t): M[i, t, 'O2'] / M[i, t, 'O'] for i, t in c}
        nl = sorted(abs(math.log(x)) for x in r2.values())
        null = math.exp(nl[min(len(nl) - 1, int(.95 * len(nl)))]) - 1
        m = {t: g([r[i, u] for i, u in c if u == t]) for t in NAT + MADE if any(u == t for _, u in c)}
        na = [r[k] for k in c if k[1] in NAT]
        ma = [r[k] for k in c if k[1] in MADE]
        wn = sum(x > 1.1 for x in na) / max(1, len(na))
        wm = sum(x > 1.1 for x in ma) / max(1, len(ma))
        ok = (len(m) > 0 and max(m.values()) <= 1, g(na) <= .92 and m.get('none', 9) <= .90, wn <= .02 and wm <= .05)
        out.append('== %s: %d patterns, %d cells, null 95th percentile %.1f %%' % (s, len(I), len(c), 100 * null))
        out.append('  cells per text ' + ' '.join('%s %d' % (t, sum(u == t for _, u in c)) for t in NAT + MADE))
        out.append('  N/O %s | natural %.3f | over 1.10: natural %.1f %%, made %.1f %% | marks %s' % (
            ' '.join('%s %.3f' % x for x in m.items()), g(na), 100 * wn, 100 * wm, ' '.join('yes' if x else 'NO' for x in ok)))
        out.append('  mean cycles for 4 KB, O to N (O2): ' + ' '.join('%s %.0f to %.0f (%.0f)' % (
            (t,) + tuple(4096 * g([M[i, u, a] for i, u in c if u == t]) for a in ('O', 'N', 'O2'))) for t in m))
        sh = sorted(M[i, 'short', 'N'] - M[i, 'short', 'O'] for i in I if (i, 'short', 'N') in M)
        out.append('  short calls: median %+.1f cycles a call' % sh[len(sh) // 2] if sh else '  no short calls')
        for x, i, t in sorted(((r[i, t], i, t) for i, t in c), reverse=True):
            if x > 1.1:
                und = ' UNDECIDED' if abs(math.log(r2[i, t])) > math.log(1.03) else ''
                pl = sorted(min(v) for v in V[i, t, 'O'].values()) + sorted(min(v) for v in V[i, t, 'O2'].values())
                out.append('     %.2f %-8s %s %s  cycles for 4 KB %.0f to %.0f, O2 %.0f, O placements and O2 placements %.0f..%.0f%s' % (
                    x, t, i, pats[i][1], 4096 * M[i, t, 'O'], 4096 * M[i, t, 'N'], 4096 * M[i, t, 'O2'], 4096 * min(pl), 4096 * max(pl), und))
        und = sum(abs(math.log(v)) > math.log(1.03) for v in r2.values())
        out.append('  undecided cells (the null pair apart by more than 3 %%): %d of %d' % (und, len(c)))
        res[s] = 'VOID' if null > .03 else 'HOLDS' if all(ok) else 'FAILS'
    out.append('five-compare stratum is reported only')
    out.append('VERDICT c=%s table=%s' % (res['c'], res['table']))
    return out


def selftest():
    P = {'g%d' % i: (s, 'p') for i, s in enumerate(['c1'] * 30 + ['table'] * 30 + ['five'] * 5)}

    def mk(q, o2=1.0, slow=0, h='h', tq=None, drop=None):
        L = []
        for n, i in enumerate(P):
            f_n = (tq if tq is not None and P[i][0] == 'table' else q)
            for t in NAT + MADE:
                for a, f in (('O', 1), ('N', 1.3 if n < slow else f_n), ('O2', o2)):
                    if drop == (i, a):
                        continue
                    for k in range(16):
                        L.append('\t'.join(map(str, ('x:' + i, a, k, t, 1, 1, h if a == 'N' else 'h', 1, 0, 2 * f + .001 * (k % 4), 8, 1, 0, 1))))
        return L

    T = [(mk(.8), 'VERDICT c=HOLDS table=HOLDS'), (mk(.95), 'VERDICT c=FAILS table=FAILS'),
         (mk(.8, tq=1.05), 'VERDICT c=HOLDS table=FAILS'), (mk(1.05, tq=.8), 'VERDICT c=FAILS table=HOLDS'),
         (mk(.8, slow=4), 'VERDICT c=FAILS table=HOLDS'), (mk(.8, o2=1.05), 'VERDICT c=VOID table=VOID'),
         (mk(.8, h='x'), 'VERDICT FAILS both'), (mk(.8, drop=('g1', 'O2')), 'VERDICT VOID an arm'),
         (mk(.8, drop=('g1', 'N'))[:0] + [l for l in mk(.8) if not l.startswith('x:g1\t')], 'VERDICT VOID the patterns')]
    ok = [judge(l, P)[-1].startswith(w) for l, w in T]
    print('verdict selftest', sum(ok), 'of', len(ok))
    return not all(ok)


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        sys.exit(selftest())
    pats = {}
    for l in open(sys.argv[2], encoding='latin-1'):
        f = l.rstrip('\n').split('\t')
        pats[f[0]] = (f[5], f[3])
    print('\n'.join(judge(open(sys.argv[1]), pats)))
