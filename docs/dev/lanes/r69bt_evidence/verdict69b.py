"""python3 -I verdict69b.py TIMES.out timed69b.tsv | --selftest: the reading of docs/dev/lanes/r69btime_rule.md (R-69 VERSION 2's ONE
population, both site classes; lane r69bt). verdict69z.py (r69zero, FROZEN, sha256 fff20a32...) with ONLY these changes (`diff` is the list):
  B1  the list is timed69b.tsv: fresh69b.tsv's rows (column 14 `fresh`) and the SEEN rows of fresh69.tsv and fresh69z.tsv (column 14
      `seen`), columns `id src cmps pattern_esc args stratum freq share d w bits wt cls set`. Only `fresh` rows are judged. The
      seen rows are PRINTED in their own block (per first list: N/O per text, cells over 1.10), never judged, never in a null.
  B2  the judged units are c.wd and c.z (stratum c of each class, column `cls`): each has its own null, marks 1 and 3 (short on its
      own mark-3 line) and its printed mark 2, exactly as verdict69z.py judges c. Each class's own line, `VERDICT c.wd=..` and
      `VERDICT c.z=..`, decides ITS OWN class (the kit manager's R-2); the combined line comes LAST, `VERDICT c=X (wd=Y z=Z)`:
      X = FAILS if either FAILS (a FAILS is a verdict, never re-run), else VOID if either is VOID, else HOLDS.
  B3  the cell's FIGURE is FIGURE below (the null's choice, the rule's "Placements, rounds, figure"); P placements of R rounds,
      round k at placement k // R % P (the timer's).
  B4  the D8 lines read `freq bits wt` per unit; table and five are reported per class and judge nothing.
  B5  (main's R-5 conditions, PRINTED, NEVER JUDGED) (1) TODAY'S figure (per placement the lowest round, then the mean: TODAY below)
      is computed beside the judged one for every unit: its null, N/O per text, marks and the result it would give; when the two
      give a class different results, the class's VERDICT line says so in a comment, and the NEW figure decides. (2) PER ARM, in
      each unit: the share of (cell, placement) whose rounds fall in TWO LEVELS (the highest over the lowest above 1.10), and of
      those placements' rounds the share at the UPPER level (above the middle of the lowest and the highest).
Arms O (today), N (the kit's branch), O2 (O built again, the null). Last line: VERDICT c=HOLDS|FAILS|VOID (wd=.. z=..)."""
import collections, math, re, sys

NAT = ('prose', 'log', 'source', 'records')
MADE = ('none', 'late', 'dense', 'near', 'freq')
SHORT = ('short',)
TEXTS = NAT + MADE + SHORT
CLS = ('wd', 'z')
STRATA = (('c', ('c1', 'c2', 'c3', 'c4')), ('table', ('table',)), ('five', ('five',)))
P, R = 4, 4   # B3: placements, rounds a placement (r67time_ptime.py's, unchanged)


def med(x):
    x = sorted(x)
    n = len(x)
    return x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2


def FIGURE(v):
    """B3: v = {placement: [cycles of its rounds]} -> the cell's figure: for each placement the MEDIAN of its rounds, then the mean
    of the placements (verdict69z.py: the lowest of its rounds, then the mean; the rule's "Placements, rounds, figure" says why)"""
    return sum(med(r) for r in v.values()) / len(v)


def TODAY(v):
    """B5 (1): verdict69z.py's figure, PRINTED beside the judged one: per placement the lowest round, then the mean"""
    return sum(min(r) for r in v.values()) / len(v)


def g(x):
    return math.exp(sum(map(math.log, x)) / len(x)) if x else float('nan')


D8 = ('wt one (the window test is (1))', 'wt test (a real window test)', 'freq rare', 'freq mid', 'freq common',
      'former bit-test class (3-4 compares in one 64-span)')


def d8_classes(p):
    freq, bits, wt = p['freq'], p['bits'], p['wt']
    out = [D8[0] if wt == 'one' else D8[1], {'rare': D8[2], 'mid': D8[3], 'common': D8[4]}.get(freq, 'freq ' + freq)]
    if str(bits) == '1':
        out.append(D8[5])
    return tuple(out)


def d8_lines(c, r, pats, name):
    out = ['  D8 classes of %s (reported apart, never judged):' % name]
    for k in D8:
        rows = sorted({i for i, _ in c if k in d8_classes(pats[i])})
        cells = [x for x in c if x[0] in rows]
        out.append('     %-55s rows %3d cells %4d N/O %s' % (k, len(rows), len(cells), '%.3f' % g([r[x] for x in cells]) if cells else '-'))
    return out


def score(c, M):
    """(null, N/O per text, marks ok, result) of the cells c under the figures M"""
    r = {(i, t): M[i, t, 'N'] / M[i, t, 'O'] for i, t in c}
    nl = sorted(abs(math.log(M[i, t, 'O2'] / M[i, t, 'O'])) for i, t in c)
    null = math.exp(nl[min(len(nl) - 1, int(.95 * len(nl)))]) - 1
    m = {t: g([r[i, u] for i, u in c if u == t]) for t in TEXTS if any(u == t for _, u in c)}
    w = {k: (lambda a: sum(x > 1.1 for x in a) / max(1, len(a)))([r[x] for x in c if x[1] in T]) for k, T in (('n', NAT), ('s', SHORT), ('m', MADE))}
    ok = (len(m) > 0 and max(m.values()) <= 1, w['n'] <= .02 and w['s'] <= .02 and w['m'] <= .05)
    return null, m, ok, ('VOID' if null > .03 else 'HOLDS' if all(ok) else 'FAILS')


def levels(c, V):
    """B5 (2): per arm, the share of (cell, placement) in two levels and the share of those rounds at the upper level"""
    out = []
    for a in ('O', 'N', 'O2'):
        two = up = n = 0
        for i, t in c:
            for r in V[i, t, a].values():
                n += 1
                if max(r) > 1.1 * min(r):
                    two += 1
                    up += sum(x > (max(r) + min(r)) / 2 for x in r)
        out.append('%s %.1f %% of %d placements in two levels, %s of their rounds upper' % (
            a, 100 * two / max(1, n), n, '%.1f %%' % (100 * up / (R * two)) if two else '-'))
    return '  rounds in two levels (B5 (2), PRINTED, NOT JUDGED): ' + '; '.join(out)


def unit(name, I, M, V, pats, judged, M0=None):
    """the lines of one unit and its result (HOLDS|FAILS|VOID), and today's figure's result (M0); judged False: printed only"""
    out = []
    c = [(i, t) for i in I for t in TEXTS if (i, t, 'O') in M]
    if not c:
        return ['== %s: no cells' % name], 'VOID', 'VOID'
    r = {(i, t): M[i, t, 'N'] / M[i, t, 'O'] for i, t in c}
    r2 = {(i, t): M[i, t, 'O2'] / M[i, t, 'O'] for i, t in c}
    nl = sorted(abs(math.log(x)) for x in r2.values())
    null = math.exp(nl[min(len(nl) - 1, int(.95 * len(nl)))]) - 1
    m = {t: g([r[i, u] for i, u in c if u == t]) for t in TEXTS if any(u == t for _, u in c)}
    na = [r[k] for k in c if k[1] in NAT]
    sa = [r[k] for k in c if k[1] in SHORT]
    ma = [r[k] for k in c if k[1] in MADE]
    wn = sum(x > 1.1 for x in na) / max(1, len(na))
    wm = sum(x > 1.1 for x in ma) / max(1, len(ma))
    ws = sum(x > 1.1 for x in sa) / max(1, len(sa))
    ok = (len(m) > 0 and max(m.values()) <= 1, wn <= .02 and ws <= .02 and wm <= .05)
    m2 = g(na) <= .92 and m.get('none', 9) <= .90
    out.append('== %s%s: %d patterns, %d cells, null 95th percentile %.1f %%' % (name, '' if judged else ' (PRINTED, NOT JUDGED)', len(I), len(c), 100 * null))
    out.append('  cells per text ' + ' '.join('%s %d' % (t, sum(u == t for _, u in c)) for t in TEXTS))
    mo2 = {t: g([r2[i, u] for i, u in c if u == t]) for t in m}
    out.append('  N/O (O2/O) %s | natural %.3f | over 1.10: natural %.1f %%, short %.1f %%, made %.1f %%%s' % (
        ' '.join('%s %.3f (%.3f)' % (t, x, mo2[t]) for t, x in m.items()), g(na), 100 * wn, 100 * ws, 100 * wm,
        ' | marks 1 3 ' + ' '.join('yes' if x else 'NO' for x in ok) if judged else ''))
    if judged:
        out.append('  mark 2 (PRINTED, NOT JUDGED): natural together %.3f (<= 0.92), none %s (<= 0.90): %s' % (
            g(na), '%.3f' % m['none'] if 'none' in m else '-', 'met' if m2 else 'not met'))
    out.append('  mean cycles for 4 KB (short: a call), O to N (O2): ' + ' '.join('%s %.0f to %.0f (%.0f)' % (
        (t,) + tuple((1 if t in SHORT else 4096) * g([M[i, u, a] for i, u in c if u == t]) for a in ('O', 'N', 'O2'))) for t in m))
    sh = sorted(M[i, 'short', 'N'] - M[i, 'short', 'O'] for i in I if (i, 'short', 'N') in M)
    out.append('  short calls: median %+.1f cycles a call' % sh[len(sh) // 2] if sh else '  no short calls')
    for x, i, t in sorted(((r[i, t], i, t) for i, t in c), reverse=True):
        if x > 1.1:
            und = ' UNDECIDED' if abs(math.log(r2[i, t])) > math.log(1.03) else ''
            pl = sorted(min(v) for v in V[i, t, 'O'].values()) + sorted(min(v) for v in V[i, t, 'O2'].values())
            u = 1 if t in SHORT else 4096
            out.append('     %.2f %-8s %s %s  cycles for %s %.0f to %.0f, O2 %.0f, O placements and O2 placements %.0f..%.0f%s' % (
                x, t, i, pats[i]['pattern_esc'], 'a call' if u == 1 else '4 KB', u * M[i, t, 'O'], u * M[i, t, 'N'], u * M[i, t, 'O2'],
                u * min(pl), u * max(pl), und))
    und = sum(abs(math.log(v)) > math.log(1.03) for v in r2.values())
    out.append('  undecided cells (the null pair apart by more than 3 %%): %d of %d' % (und, len(c)))
    res0 = None
    if M0 is not None:   # every stratum and class (R-5 1); only a judged unit's result reaches a VERDICT comment
        n0, m0, ok0, res0 = score(c, M0)
        out.append("  TODAY'S FIGURE (B5 (1), PRINTED, NOT JUDGED; the lowest round a placement, then the mean): null %.1f %% | N/O %s | marks 1 3 %s | would read %s" % (
            100 * n0, ' '.join('%s %.3f' % x for x in m0.items()), ' '.join('yes' if x else 'NO' for x in ok0), res0))
        out.append(levels(c, V))
    if judged:
        out += d8_lines(c, r, pats, name)
    v = 'VOID' if null > .03 else 'HOLDS' if all(ok) else 'FAILS'
    assert not judged or score(c, M)[3] == v
    return out, v, res0


def judge(lines, pats):
    """pats: id -> dict of the list's columns"""
    V = collections.defaultdict(lambda: collections.defaultdict(list))
    H = collections.defaultdict(set)
    flag = 0
    for l in lines:
        i, a, k, t, _, m, h, _, fl, cy = l.rstrip('\n').split('\t')[:10]
        i, t = i.split(':')[-1], t.replace('.set', '')
        H[i, t].add((m, h))
        flag |= int(fl)
        V[i, t, a][int(k) // R % P].append(float(cy))
    if flag & 1:
        return ['VERDICT VOID a counter was shared']
    if any(len(v) != P or any(len(x) != R for x in v.values()) for v in V.values()):
        return ['VERDICT VOID a placement or a round is missing']
    if {i for i, _, _ in V} != set(pats):
        return ['VERDICT VOID the patterns timed are not the patterns listed (%d of %d)' % (len({i for i, _, _ in V}), len(pats))]
    if any(set(a for i2, t2, a in V if (i2, t2) == k) != {'O', 'N', 'O2'} for k in H):
        return ['VERDICT VOID an arm is missing']
    if any(len(h) > 1 for h in H.values()):
        return ['VERDICT FAILS both: the arms give different matches ' + ' '.join('%s/%s' % k for k, h in H.items() if len(h) > 1)]
    M = {k: FIGURE(v) for k, v in V.items()}
    M0 = {k: TODAY(v) for k, v in V.items()}
    res0 = {}
    out, res = [], {}
    for k in CLS:
        for s, strata in STRATA:
            I = sorted(i for i in pats if pats[i]['set'] == 'fresh' and pats[i]['cls'] == k and pats[i]['stratum'] in strata)
            lines_, v, v0 = unit('%s.%s' % (s, k), I, M, V, pats, s == 'c', M0)
            out += lines_
            if s == 'c':
                res[k] = v if I else 'VOID'
                res0[k] = v0
    out.append('the table and five strata are reported only (their text should not move)')
    out.append('== SEEN ROWS (fresh69.tsv and fresh69z.tsv; PRINTED, NEVER JUDGED, in no null):')
    for first, tag in (('g', 'fresh69.tsv'), ('z', 'fresh69z.tsv')):
        I = sorted(i for i in pats if pats[i]['set'] == 'seen' and i.startswith(first) and pats[i]['stratum'] in STRATA[0][1])
        if I:
            out += ['  ' + x for x in unit('seen %s stratum c' % tag, I, M, V, pats, False)[0]]
    x = 'FAILS' if 'FAILS' in res.values() else 'VOID' if 'VOID' in res.values() else 'HOLDS'
    out += ['VERDICT c.%s=%s%s' % (k, res[k], '' if res0.get(k) in (None, res[k]) else
                                   "  # today's figure (the lowest round) would read %s; the new figure decides (B5 (1))" % res0[k])
            for k in CLS]   # R-2: each decides its own class
    out.append('VERDICT c=%s (wd=%s z=%s)' % (x, res['wd'], res['z']))
    return out


COLS = ('id', 'src', 'cmps', 'pattern_esc', 'args', 'stratum', 'freq', 'share', 'd', 'w', 'bits', 'wt', 'cls', 'set')


def read_list(path):
    return {f[0]: dict(zip(COLS, f)) for f in (l.rstrip('\n').split('\t') for l in open(path, encoding='latin-1') if l.strip())}


def selftest():
    DW = [('rare', 0, 'one'), ('mid', 0, 'one'), ('common', 0, 'one'), ('rare', 0, 'test'), ('mid', 0, 'test'), ('common', 1, 'test')]
    P_ = {}
    n = 0
    for k in CLS:
        for s, cnt in (('c1', 30), ('table', 10), ('five', 5)):
            for j in range(cnt):
                f, b, wt = DW[j % 6] if s == 'c1' else ('rare', 0, 'one')
                P_['b%03d' % n] = dict(stratum=s, pattern_esc='p', freq=f, bits=b, wt=wt, cls=k, set='fresh')
                n += 1
    for j in range(6):
        P_['g%03d' % j] = dict(stratum='c2', pattern_esc='p', freq='rare', bits=0, wt='-', cls='wd', set='seen')
        P_['z%03d' % j] = dict(stratum='c3', pattern_esc='p', freq='rare', bits=0, wt='one', cls='z', set='seen')

    def mk(q, o2=1.0, slow=0, h='h', cq=None, seenq=None, drop=None, sq=None, st=0, split=None):
        L = []
        for n, i in enumerate(P_):
            p = P_[i]
            f_n = cq.get(p['cls'], q) if cq and p['stratum'] == 'c1' else seenq if (seenq and p['set'] == 'seen') else q
            for t in TEXTS:
                nf = 1.3 if (n < slow and p['cls'] == 'wd') else 1.2 if (t in SHORT and n < st) else sq if (sq is not None and t in SHORT and p['stratum'] == 'c1') else f_n
                for a, f in (('O', 1), ('N', nf), ('O2', o2)):
                    if drop == (i, a):
                        continue
                    for k in range(P * R):
                        z = k // R % P
                        # split: at one placement, ONE round of O's four lands a level lower (a lucky process: the void runs' shape);
                        # the lowest-round figure moves O by a quarter of the gap (a VOID), the median does not
                        sp = .5 if (split and a == 'O' and z == 1 and k % R == 0 and p['stratum'] == 'c1') else 1
                        L.append('\t'.join(map(str, ('x:' + i, a, k, t, 1, 1, h if a == 'N' else 'h', 1, 0, 2 * f * sp + .001 * (k % R), 8, 1, 0, 1))))
        return L

    T = [(mk(.8), 'VERDICT c=HOLDS (wd=HOLDS z=HOLDS)'), (mk(.95), 'VERDICT c=HOLDS'), (mk(1.01), 'VERDICT c=FAILS (wd=FAILS z=FAILS)'),
         (mk(.8, cq={'z': 1.05}), 'VERDICT c=FAILS (wd=HOLDS z=FAILS)'),   # B2: one class failing fails the verdict
         (mk(.8, cq={'wd': 1.05}), 'VERDICT c=FAILS (wd=FAILS z=HOLDS)'),
         (mk(.95, sq=1.02), 'VERDICT c=FAILS'), (mk(.8, st=2), 'VERDICT c=FAILS'),
         (mk(.8, slow=4), 'VERDICT c=FAILS (wd=FAILS z=HOLDS)'), (mk(.8, o2=1.05), 'VERDICT c=VOID'),
         (mk(.8, seenq=1.5), 'VERDICT c=HOLDS'),   # B1: the seen rows never judge
         (mk(.8, split=True), 'VERDICT c=HOLDS'),   # B3: a process split inside one placement does not void the null
         (mk(.8, h='x'), 'VERDICT FAILS both'), (mk(.8, drop=('b001', 'O2')), 'VERDICT VOID an arm'),
         ([l for l in mk(.8) if not l.startswith('x:b001\t')], 'VERDICT VOID the patterns')]
    ok = [judge(l, P_)[-1].startswith(w) for l, w in T]
    j2 = judge(mk(.8, split=True), P_)   # the lucky-process case: the new figure holds, today's voids, and the class lines say so
    ok.append(j2[-3].startswith("VERDICT c.wd=HOLDS  # today's figure (the lowest round) would read VOID") and j2[-1].startswith('VERDICT c=HOLDS')
              and any(x.startswith('  rounds in two levels') and 'O 25.0 %' in x for x in j2))
    j = judge(mk(.8, cq={'z': 1.05}), P_)
    ok.append(j[-3:] == ['VERDICT c.wd=HOLDS', 'VERDICT c.z=FAILS', 'VERDICT c=FAILS (wd=HOLDS z=FAILS)'])   # R-2: the class lines, then the combined
    for (l, w), o in zip(T, ok):
        if not o:
            print('selftest case WRONG: want', w, 'got', judge(l, P_)[-1])
    print('verdict selftest', sum(ok), 'of', len(ok))
    rep = judge(mk(.8), P_)
    ok2 = []
    for u in CLS:
        blk = rep[next(j for j, x in enumerate(rep) if x.startswith('  D8 classes of c.%s' % u)):][:len(D8) + 1]
        want = {D8[0]: 15, D8[1]: 15, D8[2]: 10, D8[3]: 10, D8[4]: 10, D8[5]: 5}
        for k in D8:
            m = next((re.search(r' rows +(\d+) cells +(\d+) N/O', x) for x in blk if x.strip().startswith(k)), None)
            ok2.append(bool(m) and int(m[1]) == want[k] and int(m[2]) == want[k] * len(TEXTS))
    ok2.append(any(x.startswith('== SEEN ROWS') for x in rep) and sum('seen fresh69' in x for x in rep) == 2)
    print('D8 selftest', sum(ok2), 'of', len(ok2))
    return not (all(ok) and all(ok2))


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        sys.exit(selftest())
    print('\n'.join(judge(open(sys.argv[1]), read_list(sys.argv[2]))))
