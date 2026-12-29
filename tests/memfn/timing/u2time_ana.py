"""u2time: u2time_rule.md carried out. If the two differ, the rule file holds.
  python3 -I u2time_ana.py ROWS.tsv CENSUS.tsv RESULT.tsv ROUNDS SLOWER.tsv > verdict.txt     --selftest: made-up figures
The LAST line printed is the whole outcome: `VERDICT LAND|HOLD|VOID <why> | slower cells N: SLOWER.tsv`.
A cell is NEW over OLD for one (box, compiler-level, pattern, text): the median over ROUNDS rounds of each program's figure
(cycles a byte where the counters run, else ns; a call for `short`). `short` is read as NEW minus OLD a call, never a ratio."""
import collections, math, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NAT = ('prose', 'log', 'source', 'records'); MADE = ('none', 'late', 'dense', 'near', 'freq'); RATIO = MADE + NAT
CAP, MEAN, NULLMAX = 1.03, 1.00, 0.05
SHORT_SLACK = {'cy': 5.0, 'ns': 2.0}      # PROPOSAL (open choice 3): a short cell's delta may pass the null band by this, a call
gm = lambda x: math.exp(sum(map(math.log, x)) / len(x)) if x else float('nan')


def load(rows, census, res):
    R = {r['id']: r for r in rows}
    V = collections.defaultdict(list); H = collections.defaultdict(set); red = []; X = collections.defaultdict(list)
    for l in res:
        f = l.rstrip('\n').split('\t')
        if len(f) != 16:
            red.append('a result line of %d fields' % len(f)); continue
        box, cell, r, i, a, t, unit, n, h, rep, fl, cy, ins, tk, ms, ns = f; t = t.replace('.set', '')
        v = float(cy) if float(cy) > 0 else float(ns); u = 'cy' if float(cy) > 0 else 'ns'
        V[box, cell, i, t, a].append((v, u)); H[box, i, t].add((n, h)); X[box, cell, i, t, a].append((float(ins), float(tk), float(ms)))
        if fl != '0':
            red.append('flag %s %s %s %s %s' % (fl, cell, i, a, t))
    vec = {}
    for c in census:
        if c['code_moved'] == 'y':
            vec[c['box'], '%s-%s' % (c['compiler'], c['level']), c['id']] = int(c['vec_new'].split(':')[1]) > int(c['vec_old'].split(':')[1])
    return R, V, H, red, vec, X


def judge(rows, census, res, rounds):
    R, V, H, red, vec, X = load(rows, census, res); out = []; p = out.append; slower = []
    wrong = ['answers differ %s %s %s' % (b, i, t) for (b, i, t), h in H.items() if len(h) > 1]
    want = collections.defaultdict(set)
    for (b, cell, i, t, a) in V:
        want[b, cell, i, t].add(a)
    short = ['rounds missing %s %s %s %s' % (k[0], k[1], k[2], k[3]) for k in want
             for a in ('OLD', 'NEW', 'OLD2') if len(V.get((*k, a), ())) != rounds]
    wrong += [x for x in red if x.startswith('flag') and int(x.split()[1]) & 2]
    red = [x for x in red if not x.startswith('flag') or int(x.split()[1]) & 1]   # a shared counter: the run is not read
    if short or red:
        why = (short + red)[:3]; p('VOID: the run is incomplete: %d: %s' % (len(short) + len(red), why))
        return out + ['VERDICT VOID incomplete (%s) | slower cells 0: -' % why[0]], slower
    med = {k: st.median(x[0] for x in v) for k, v in V.items()}; unit = {k[:2]: v[0][1] for k, v in V.items()}
    cells = sorted({k[:2] for k in want}); fails = []; void = []
    for bc in cells:
        b, cell = bc; u = unit[bc]; I = sorted({k[2] for k in want if k[:2] == bc})
        rt = lambda i, t, a='NEW': med[(b, cell, i, t, a)] / med[(b, cell, i, t, 'OLD')] if (b, cell, i, t, a) in med else None
        nl = {}
        for t in RATIO:
            x = sorted(abs(math.log(v)) for i in I if (v := rt(i, t, 'OLD2')))
            if x:
                nl[t] = math.exp(x[min(len(x) - 1, int(.95 * len(x)))]) - 1
        sd = sorted(abs(med[(b, cell, i, 'short', 'OLD2')] - med[(b, cell, i, 'short', 'OLD')]) for i in I if (b, cell, i, 'short', 'OLD') in med)
        band = sd[min(len(sd) - 1, int(.95 * len(sd)))] if sd else 0.0
        p('== %s %s: %d movers timed, %s; null 95th percentile: %s; short %.2f %s a call' % (
            b, cell, len(I), 'cycles' if u == 'cy' else 'ns', ' '.join('%s %.1f%%' % (t, 100 * v) for t, v in nl.items()), band, u))
        if nl and max(nl.values()) > NULLMAX:
            void.append('%s %s null %s' % (b, cell, ','.join(t for t, v in nl.items() if v > NULLMAX))); p('  VOID: the null is over 5 %'); continue
        G = {'all': I, 'bands 2-3 [WALK-APART]': [i for i in I if R[i]['band'] in ('2', '3')],
             'vectorized (NEW only)': [i for i in I if vec.get((b, cell, i))], 'scalar': [i for i in I if not vec.get((b, cell, i))]}
        for s in sorted({R[i]['src'] for i in I}):
            G['src ' + s] = [i for i in I if R[i]['src'] == s]
        for f in sorted({R[i]['form'] for i in I}):
            G['form ' + f] = [i for i in I if R[i]['form'] == f]
        for g, J in G.items():
            if J:
                ms = ' '.join('%s %.3f' % (t, gm([v for i in J if (v := rt(i, t))])) for t in RATIO if any(rt(i, t) for i in J))
                ds = [med[(b, cell, i, 'short', 'NEW')] - med[(b, cell, i, 'short', 'OLD')] for i in J if (b, cell, i, 'short', 'OLD') in med]
                p('  %-24s n %3d  %s  short %+.2f %s a call (median)' % (g, len(J), ms, st.median(ds) if ds else 0, u))
        f = []
        for t in RATIO:                                       # mark 2: per text mean at most 1.00 (all movers of the cell)
            x = [v for i in I if (v := rt(i, t))]
            if x and gm(x) > MEAN:
                f.append('mean %s %.4f' % (t, gm(x)))
        for i in I:
            for t in RATIO:
                v = rt(i, t)
                if v is None:
                    continue
                if v > CAP:                                     # mark 1: no cell over 1.03
                    f.append('cell %.3f %s %s' % (v, R[i]['pattern_esc'], t))
                if v > 1 + nl.get(t, 0):                        # the verdict's list (D240): every cell past the null band
                    k = (b, cell, i, t); xo, xn = (tuple(st.median(z) for z in zip(*X[(*k, a)])) for a in ('OLD', 'NEW'))
                    slower.append((b, cell, i, R[i]['src'], R[i]['band'], R[i]['form'], 'vec' if vec.get((b, cell, i)) else 'scalar',
                                   t, '%.4f' % v, '%.3f' % med[(*k, 'OLD')], '%.3f' % med[(*k, 'NEW')], u, '%.1f%%' % (100 * nl.get(t, 0)),
                                   '%.2f/%.2f/%.4f' % xo, '%.2f/%.2f/%.4f' % xn, R[i]['pattern_esc']))
            if (b, cell, i, 'short', 'OLD') in med:
                d = med[(b, cell, i, 'short', 'NEW')] - med[(b, cell, i, 'short', 'OLD')]
                if d > band + SHORT_SLACK[u]:                   # the short-call mark, an absolute delta a call
                    f.append('short %+.2f %s %s' % (d, u, R[i]['pattern_esc']))
                if d > band:
                    slower.append((b, cell, i, R[i]['src'], R[i]['band'], R[i]['form'], 'vec' if vec.get((b, cell, i)) else 'scalar',
                                   'short', '%+.3f' % d, '%.3f' % med[(b, cell, i, 'short', 'OLD')], '%.3f' % med[(b, cell, i, 'short', 'NEW')],
                                   u + '/call', '%.3f' % band, '-', '-', R[i]['pattern_esc']))
        p('  marks: %s' % ('hold' if not f else 'FAIL %d: %s' % (len(f), '; '.join(f[:12]) + (' ...' if len(f) > 12 else ''))))
        if f:
            fails.append('%s %s %d' % (b, cell, len(f)))
    if wrong:
        fails.insert(0, 'answers differ %d' % len(wrong)); p('WRONG: %s' % wrong[:4])
    if void:
        v = 'VERDICT VOID null over 5 %%: %s' % '; '.join(void)
    elif fails:
        v = 'VERDICT HOLD marks fail: %s' % '; '.join(fails)
    else:
        v = 'VERDICT LAND every mark holds in %d cells' % len(cells)
    return out + [v], slower


SLOWCOLS = 'box\tcell\tid\tsrc\tband\tform\tvec\ttext\tratio_or_delta\told\tnew\tunit\tnull\told_ins/taken/miss\tnew_ins/taken/miss\tpattern_esc'


def fake(kind, rounds=5):
    import random
    r = random.Random(7); rows = [dict(id='p%d' % k, src='new', band=str(1 + k % 4), form='cmp', pattern_esc='p%d' % k) for k in range(40)]
    census = [dict(box='Linux-x86_64', compiler='gcc-15', level='O2', id=x['id'], code_moved='y', vec_old='n:0', vec_new='n:0') for x in rows]
    res = []
    for x in rows:
        for t in RATIO + ('short',):
            for a in ('OLD', 'NEW', 'OLD2'):
                q = 1.0
                if a == 'NEW' and kind == 'slow' and x['id'] == 'p3' and t == 'near':
                    q = 1.10
                if a == 'NEW' and kind == 'mean' and t == 'dense':
                    q = 1.02
                if a == 'NEW' and kind == 'fast':
                    q = 0.9
                if a == 'NEW' and kind == 'short' and t == 'short' and x['id'] == 'p5':
                    q = 1.5
                for k in range(rounds - (1 if kind == 'missing' and x['id'] == 'p0' and a == 'NEW' and t == 'prose' else 0)):
                    s = .3 if kind == 'noisy' and a == 'OLD2' else .002
                    v = (40.0 if t == 'short' else 2.0) * q * r.gauss(1, s)
                    h = 'ff' if kind == 'wrong' and a == 'NEW' and t == 'log' else '00'
                    res.append('\t'.join(['Linux-x86_64', 'gcc-15-O2', str(k), x['id'], a, t, '1', '3', h, '9', '0', '%.4f' % v, '1', '1', '0', '1']))
    return rows, census, res


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        W = dict(fast='VERDICT LAND', slow='VERDICT HOLD', mean='VERDICT HOLD', short='VERDICT HOLD', wrong='VERDICT HOLD',
                 noisy='VERDICT VOID null', missing='VERDICT VOID incomplete'); n = 0
        for k, w in W.items():
            o, s = judge(*fake(k), 5); g = o[-1].startswith(w); n += g; print(k, 'ok' if g else 'WRONG: ' + o[-1])
        o, s = judge(*fake('slow'), 5); g = any(x[2] == 'p3' and x[7] == 'near' for x in s); n += g; print('slower list', 'ok' if g else 'WRONG')
        print('u2time_ana selftest %d of %d' % (n, len(W) + 1)); sys.exit(n < len(W) + 1)
    import u2time_lib as L
    rows, census, res, rounds, sl = L.read_pop(sys.argv[1]), L.read_pop(sys.argv[2]), open(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    o, s = judge(rows, census, res, rounds)
    with open(sl, 'w') as f:
        f.write(SLOWCOLS + '\n' + ''.join('\t'.join(x) + '\n' for x in s))
    o[-1] += ' | slower cells %d: %s' % (len(s), sl)
    print('\n'.join(o))
