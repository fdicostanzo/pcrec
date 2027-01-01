"""python3 -I verdict69z.py TIMES.out fresh69z.tsv | --selftest: the reading of docs/dev/lanes/r69ztime_rule.md (R-69's SECOND population,
the w = d = 0 class; lane r69zero). verdict69.py (r69list, FROZEN, sha256 11f443d7...) with ONLY these changes (`diff` is the list):
  Z1  `short` is JUDGED (main's R-12 R3): its own text in mark 1, and in mark 3 with its OWN line (short cells above 1.10: at most
      2 %), not pooled with the natural or the made cells; it is in the null (texts69z.py's different pieces; its figure is cycles a
      CALL, a ratio of two programs on the same pieces like every other cell).
  Z2  mark 2 (natural together <= 0.92, none <= 0.90) is no longer a mark (R-11 item 4: the question is "no slower") but is still
      COMPUTED AND PRINTED (R-12 R4) on its own line; it changes no verdict.
  Z4  (main's R-15) mark 1's line prints each text's O2/O mean beside its N/O, in brackets: a print only, no mark changes.
  Z3  the report-apart lines (D8) read fresh69z.tsv's `freq bits wt` columns (written at draw time): wt one / test, the frequency
      bucket, the former bit-test class. All rows are w = d = 0 by the draw, so verdict69.py's w/d classes have one member.
verdict3.py plus the D8 report-apart lines: classes from the list's columns (written at draw time), never a time, never a build.
TIMES lines as loopwhy's ptime.py writes them: `s:ID ARM ROUND text units matches hash repeats flags cy ins jumps misses ns`,
cy a byte (a call for `short`). Arms O (today), N (the kit's branch), O2 (O built again, the null).
Last line: VERDICT c=HOLDS|FAILS|VOID. The table and five strata are printed only (r67time_rule.md, AMENDED).
The D8 classes are printed for stratum c and judge nothing."""
import collections, math, re, sys

NAT = ('prose', 'log', 'source', 'records')
MADE = ('none', 'late', 'dense', 'near', 'freq')
SHORT = ('short',)   # Z1
TEXTS = NAT + MADE + SHORT
STRATA = (('c', ('c1', 'c2', 'c3', 'c4')), ('table', ('table',)), ('five', ('five',)))


def g(x):
    return math.exp(sum(map(math.log, x)) / len(x)) if x else float('nan')


D8 = ('wt one (the window test is (1))', 'wt test (a real window test)', 'freq rare', 'freq mid', 'freq common',
      'former bit-test class (3-4 compares in one 64-span)')   # Z3


def d8_classes(p):
    """Z3: the report-apart classes of a pats entry (stratum, pattern[, freq, bits, wt]) by the columns written at draw time"""
    if len(p) < 5:
        return ()
    freq, bits, wt = p[2], p[3], p[4]
    out = [D8[0] if wt == 'one' else D8[1], {'rare': D8[2], 'mid': D8[3], 'common': D8[4]}.get(freq, 'freq ' + freq)]
    if str(bits) == '1':
        out.append(D8[5])
    return tuple(out)


def d8_lines(M, c, r, pats):
    """reported apart, never judged: per class, its rows, cells and N/O over the judged stratum's cells (r: (id, text) -> N/O)"""
    out = ['  D8 classes of stratum c (reported apart, never judged):']
    for k in D8:
        rows = sorted({i for i, _ in c if k in d8_classes(pats[i])})
        cells = [x for x in c if x[0] in rows]
        out.append('     %-55s rows %3d cells %4d N/O %s' % (k, len(rows), len(cells), '%.3f' % g([r[x] for x in cells]) if cells else '-'))
    return out


def judge(lines, pats):
    """pats: id -> (stratum, pattern[, d, w, bits])"""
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
        c = [(i, t) for i in I for t in TEXTS if (i, t, 'O') in M]   # Z1: short is a judged cell
        r = {(i, t): M[i, t, 'N'] / M[i, t, 'O'] for i, t in c}
        r2 = {(i, t): M[i, t, 'O2'] / M[i, t, 'O'] for i, t in c}
        nl = sorted(abs(math.log(x)) for x in r2.values())
        null = math.exp(nl[min(len(nl) - 1, int(.95 * len(nl)))]) - 1
        m = {t: g([r[i, u] for i, u in c if u == t]) for t in TEXTS if any(u == t for _, u in c)}
        na = [r[k] for k in c if k[1] in NAT]
        sa = [r[k] for k in c if k[1] in SHORT]   # Z1: short's own mark-3 line
        ma = [r[k] for k in c if k[1] in MADE]
        wn = sum(x > 1.1 for x in na) / max(1, len(na))
        wm = sum(x > 1.1 for x in ma) / max(1, len(ma))
        ws = sum(x > 1.1 for x in sa) / max(1, len(sa))
        ok = (len(m) > 0 and max(m.values()) <= 1, wn <= .02 and ws <= .02 and wm <= .05)   # Z2: marks 1 and 3
        m2 = g(na) <= .92 and m.get('none', 9) <= .90   # Z2: mark 2, printed only
        out.append('== %s: %d patterns, %d cells, null 95th percentile %.1f %%' % (s, len(I), len(c), 100 * null))
        out.append('  cells per text ' + ' '.join('%s %d' % (t, sum(u == t for _, u in c)) for t in TEXTS))
        mo2 = {t: g([r2[i, u] for i, u in c if u == t]) for t in m}   # R-15: O2/O beside N/O on mark 1's line, a print only
        out.append('  N/O (O2/O) %s | natural %.3f | over 1.10: natural %.1f %%, short %.1f %%, made %.1f %% | marks 1 3 %s' % (
            ' '.join('%s %.3f (%.3f)' % (t, x, mo2[t]) for t, x in m.items()), g(na), 100 * wn, 100 * ws, 100 * wm, ' '.join('yes' if x else 'NO' for x in ok)))
        out.append('  mark 2 (PRINTED, NOT JUDGED; R-12 R4): natural together %.3f (<= 0.92), none %s (<= 0.90): %s' % (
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
                    x, t, i, pats[i][1], 'a call' if u == 1 else '4 KB', u * M[i, t, 'O'], u * M[i, t, 'N'], u * M[i, t, 'O2'], u * min(pl), u * max(pl), und))
        und = sum(abs(math.log(v)) > math.log(1.03) for v in r2.values())
        out.append('  undecided cells (the null pair apart by more than 3 %%): %d of %d' % (und, len(c)))
        if s == 'c':
            out += d8_lines(M, c, r, pats)
        res[s] = 'VOID' if null > .03 else 'HOLDS' if all(ok) else 'FAILS'
    out.append('the table and five strata are reported only (their text should not move)')
    out.append('VERDICT c=%s' % res['c'])
    return out


def selftest():
    # c1 rows cycle through the D8 classes: (d, w, bits) per row index mod 6
    DW = [('rare', 0, 'one'), ('mid', 0, 'one'), ('common', 0, 'one'), ('rare', 0, 'test'), ('mid', 0, 'test'), ('common', 1, 'test')]   # Z3
    P = {'g%d' % i: (s, 'p') + (DW[i % 6] if s == 'c1' else ('rare', 0, 'one')) for i, s in enumerate(['c1'] * 30 + ['table'] * 30 + ['five'] * 5)}

    def mk(q, o2=1.0, slow=0, h='h', tq=None, drop=None, sq=None, st=0):
        L = []
        for n, i in enumerate(P):
            f_n = (tq if tq is not None and P[i][0] == 'table' else q)
            for t in TEXTS:
                nf = 1.3 if n < slow else 1.2 if (t in SHORT and n < st) else sq if (sq is not None and t in SHORT and n < 30) else f_n   # sq: the c1 rows' short cells; st: rows whose short cell is 1.2
                for a, f in (('O', 1), ('N', nf), ('O2', o2)):
                    if drop == (i, a):
                        continue
                    for k in range(16):
                        L.append('\t'.join(map(str, ('x:' + i, a, k, t, 1, 1, h if a == 'N' else 'h', 1, 0, 2 * f + .001 * (k % 4), 8, 1, 0, 1))))
        return L

    T = [(mk(.8), 'VERDICT c=HOLDS'), (mk(.95), 'VERDICT c=HOLDS'), (mk(1.01), 'VERDICT c=FAILS'),   # Z2: .95 holds (mark 2 is gone)
         (mk(.95, sq=1.02), 'VERDICT c=FAILS'),   # Z1: short alone over 1.00 fails mark 1
         (mk(.8, sq=.8), 'VERDICT c=HOLDS'),
         (mk(.8, st=2), 'VERDICT c=FAILS'),   # Z1: 2 of 30 short cells over 1.10 (6.7 %) fail short's OWN line (pooled with the 120 natural cells: 1.3 %, a hold)
         (mk(.8, tq=1.05), 'VERDICT c=HOLDS'), (mk(1.05, tq=.8), 'VERDICT c=FAILS'),
         (mk(.8, slow=4), 'VERDICT c=FAILS'), (mk(.8, o2=1.05), 'VERDICT c=VOID'),
         (mk(.8, h='x'), 'VERDICT FAILS both'), (mk(.8, drop=('g1', 'O2')), 'VERDICT VOID an arm'),
         (mk(.8, drop=('g1', 'N'))[:0] + [l for l in mk(.8) if not l.startswith('x:g1\t')], 'VERDICT VOID the patterns')]
    ok = [judge(l, P)[-1].startswith(w) for l, w in T]
    print('verdict selftest', sum(ok), 'of', len(ok))
    # one case per D8 class: 30 c1 rows, 5 in each of the six (d, w, bits) cells; the class's line must name 5 rows (w=d=0 ... unread), the
    # bit-test class the 5 rows of its own cell, and no class line may change the verdict (classes overlap: the bit-test cell is w>d, d=0 too)
    rep = judge(mk(.8), P)
    lines = {k: next((x for x in rep if x.strip().startswith(k)), '') for k in D8}
    want = {D8[0]: 15, D8[1]: 15, D8[2]: 10, D8[3]: 10, D8[4]: 10, D8[5]: 5}   # 30 c1 rows, the six cells of DW 5 each; classes overlap
    ok2 = []
    for k in D8:
        m = re.search(r' rows +(\d+) cells +(\d+) N/O', lines[k])
        ok2.append(bool(m) and int(m[1]) == want[k] and int(m[2]) == want[k] * len(TEXTS))
        print('D8 class %-55s %s' % (k, 'ok' if ok2[-1] else 'WRONG: ' + lines[k]))
    ok2.append(rep[-1] == 'VERDICT c=HOLDS')
    print('D8 selftest', sum(ok2), 'of', len(ok2))
    return not (all(ok) and all(ok2))


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        sys.exit(selftest())
    pats = {}
    for l in open(sys.argv[2], encoding='latin-1'):
        f = l.rstrip('\n').split('\t')
        pats[f[0]] = (f[5], f[3], f[6], f[10], f[11])   # Z3: stratum, pattern, freq, bits, wt
    print('\n'.join(judge(open(sys.argv[1]), pats)))
