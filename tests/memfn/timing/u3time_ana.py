"""u3time: u3time_rule.md carried out. If the two differ, the rule file holds.
  python3 -I -B u3time_ana.py CENSUS.tsv RESULT.tsv ROUNDS SLOWER.tsv > verdict.txt        --selftest: made-up figures
The LAST line printed is the whole outcome: `VERDICT w32=.. w16=.. q16=.. | slower cells N: SLOWER.tsv`, each row KEEP, DELETE,
VOID or `-` (no cell of its verdict box in this run). A cell is ON over OFF for one (box, compiler-level-target, pattern, text):
the median over ROUNDS rounds of each program's figure (cycles a byte where the counters run, else ns; a call for the short
texts, read as ON minus OFF a call, never a ratio). FUNC (arm F) is reported beside ON, never judged. The arms are the census's
letters: O OFF, N ON, F FUNC, P OFF2."""
import collections, math, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

KINDS = {'none': ('none',), 'natural': ('prose', 'log', 'source', 'records'), 'packed': ('dense', 'near', 'alt'),
         'gaps': ('gap8', 'gap24', 'gap100')}
RATIO = tuple(t for v in KINDS.values() for t in v); SHORT = ('short15', 'short63', 'short255')
G1, G2A, G2B, NULLMAX = 1.00, 1.10, 1.02, 0.05
SLACK = {'cy': 5.0, 'ns': 2.0}; CELLSLACK = {'cy': 20.0, 'ns': 8.0}
LEVELS = ('w32', 'w16', 'q16')
gm = lambda x: math.exp(sum(map(math.log, x)) / len(x)) if x else float('nan')


def level_row(tok):
    """the level row a mover belongs to: its token's TOP level (w32+w16 is w32's)"""
    v = tok.split('@', 1)[1] if '@' in tok else ''
    return v.split('+')[0] if v else None


def verdict_cell(box, cell, lv):
    """is (box, cell) a verdict cell of level row lv? x86 rows: every cell on Linux-x86_64; q16: gcc cells on Darwin-arm64
    (open choice 4), Apple clang reported"""
    if lv in ('w32', 'w16'):
        return box == 'Linux-x86_64'
    return box == 'Darwin-arm64' and cell.startswith('gcc-')


def judge(census, res, rounds):
    V = collections.defaultdict(list); H = collections.defaultdict(set); red = []; X = collections.defaultdict(list)
    for l in res:
        f = l.rstrip('\n').split('\t')
        if len(f) != 16:
            red.append('a result line of %d fields' % len(f)); continue
        box, cell, r, i, a, t, unit, n, h, rep, fl, cy, ins, tk, ms, ns = f
        v = float(cy) if float(cy) > 0 else float(ns); u = 'cy' if float(cy) > 0 else 'ns'
        V[box, cell, i, t, a].append((v, u)); H[box, i, t].add((n, h)); X[box, cell, i, t, a].append((float(ins), float(tk), float(ms)))
        if fl != '0':
            red.append('flag %s %s %s %s %s' % (fl, cell, i, a, t))
    C = {}
    for c in census:
        if c['code_moved'] == 'y':
            C[c['box'], '%s-%s-%s' % (c['compiler'], c['level'], c['target']), c['id']] = c
    out = []; p = out.append; slower = []
    wrong = ['answers differ %s %s %s' % (b, i, t) for (b, i, t), h in H.items() if len(h) > 1]
    wrong += [x for x in red if x.startswith('flag') and int(x.split()[1]) & 2]
    red = [x for x in red if not x.startswith('flag') or int(x.split()[1]) & 1]
    want = collections.defaultdict(set)
    for (b, cell, i, t, a) in V:
        want[b, cell, i, t].add(a)
    short = ['rounds missing %s %s %s %s %s' % (*k, a) for k in want for a in 'ONFP' if len(V.get((*k, a), ())) != rounds]
    state = {lv: [] for lv in LEVELS}           # per level row: 'hold' / 'fail' / 'void' per verdict cell
    if short or red:
        why = (short + red)[:3]; p('VOID: the run is incomplete: %d: %s' % (len(short) + len(red), why))
        return out + ['VERDICT ' + ' '.join('%s=VOID' % lv for lv in LEVELS) + ' incomplete (%s)' % why[0]], slower
    med = {k: st.median(x[0] for x in v) for k, v in V.items()}; unit = {k[:2]: v[0][1] for k, v in V.items()}
    for bc in sorted({k[:2] for k in want}):
        b, cell = bc; u = unit[bc]
        I = sorted({k[2] for k in want if k[:2] == bc and (b, cell, k[2]) in C})
        rt = lambda i, t, a='N': med[(b, cell, i, t, a)] / med[(b, cell, i, t, 'O')] if (b, cell, i, t, a) in med and (b, cell, i, t, 'O') in med else None
        dl = lambda i, t, a='N': med[(b, cell, i, t, a)] - med[(b, cell, i, t, 'O')] if (b, cell, i, t, a) in med and (b, cell, i, t, 'O') in med else None
        nl = {}
        for t in RATIO:
            x = sorted(abs(math.log(v)) for i in I if (v := rt(i, t, 'P')))
            if x:
                nl[t] = math.exp(x[min(len(x) - 1, int(.95 * len(x)))]) - 1
        band = {}
        for t in SHORT:
            x = sorted(abs(v) for i in I if (v := dl(i, t, 'P')) is not None)
            band[t] = x[min(len(x) - 1, int(.95 * len(x)))] if x else 0.0
        p('== %s %s: %d movers, %s; null 95th pct: %s; short bands %s' % (b, cell, len(I), 'cycles' if u == 'cy' else 'ns',
          ' '.join('%s %.1f%%' % (t, 100 * v) for t, v in nl.items()), ' '.join('%s %.2f' % kv for kv in band.items())))
        isvoid = bool(nl) and max(nl.values()) > NULLMAX
        if isvoid:
            p('  VOID: the null is over 5 %% (%s)' % ','.join(t for t, v in nl.items() if v > NULLMAX))
        for lv in LEVELS:
            J = [i for i in I if level_row(C[b, cell, i]['token']) == lv]
            if not J:
                continue
            judged = verdict_cell(b, cell, lv); f = []
            G = {'all': J, 'off-vectorized': [i for i in J if int(C[b, cell, i]['vec_off'].split(':')[1]) > 0]}
            for key in ('cls', 'band', 'shape'):
                for v in sorted({C[b, cell, i][key] for i in J}):
                    G['%s %s' % (key, v)] = [i for i in J if C[b, cell, i][key] == v]
            G['d>0'] = [i for i in J if C[b, cell, i]['d'] not in ('0', '-')]
            for g, K in G.items():
                if K:
                    ms = ' '.join('%s %.3f' % (k, gm([v for i in K for t in ts if (v := rt(i, t))])) for k, ts in KINDS.items()
                                  if any(rt(i, t) for i in K for t in ts))
                    fs = ' '.join('%s %.3f' % (k, gm([v for i in K for t in ts if (v := rt(i, t, 'F'))])) for k, ts in KINDS.items()
                                  if any(rt(i, t, 'F') for i in K for t in ts))
                    sd = ' '.join('%s %+.2f' % (t, st.median(x)) for t in SHORT if (x := [v for i in K if (v := dl(i, t)) is not None]))
                    p('  %s %-22s n %3d  ON %s | FUNC %s | short %s %s' % (lv, g, len(K), ms, fs, sd, u))
            for k, ts in KINDS.items():                               # G1: pooled per text kind
                x = [v for i in J for t in ts if (v := rt(i, t))]
                if x and gm(x) > G1:
                    f.append('G1 %s %.4f' % (k, gm(x)))
            x = [v for i in J if (v := rt(i, 'near'))]                 # G2b: the near-miss mean
            if x and gm(x) > G2B:
                f.append('G2b near %.4f' % gm(x))
            for t in SHORT:                                           # S: the short-call median delta
                x = [v for i in J if (v := dl(i, t)) is not None]
                if x and st.median(x) > band[t] + SLACK[u]:
                    f.append('S %s median %+.2f' % (t, st.median(x)))
            for i in J:
                pe = C[b, cell, i]
                for t in RATIO:
                    v = rt(i, t)
                    if v is None:
                        continue
                    if v > G2A:                                        # G2a: the worst cell
                        f.append('G2a %.3f %s %s' % (v, i, t))
                    if v > 1 + nl.get(t, 0):                           # the list to main (D240): every cell past the null
                        k = (b, cell, i, t); xo, xn = (tuple(st.median(z) for z in zip(*X[(*k, a)])) for a in 'ON')
                        fr = rt(i, t, 'F')
                        slower.append((b, cell, lv, i, pe['cls'], pe['band'], pe['shape'], t, '%.4f' % v, '%.4f' % fr if fr else '-',
                                       u, '%.1f%%' % (100 * nl.get(t, 0)), '%.2f/%.2f/%.4f' % xo, '%.2f/%.2f/%.4f' % xn))
                for t in SHORT:
                    d = dl(i, t)
                    if d is None:
                        continue
                    if d > band[t] + CELLSLACK[u]:
                        f.append('S-cell %+.2f %s %s' % (d, i, t))
                    if d > band[t]:
                        fd = dl(i, t, 'F')
                        slower.append((b, cell, lv, i, pe['cls'], pe['band'], pe['shape'], t, '%+.3f' % d, '%+.3f' % fd if fd is not None else '-',
                                       u + '/call', '%.3f' % band[t], '-', '-'))
            tag = 'verdict' if judged else 'reported'
            p('  %s marks (%s): %s' % (lv, tag, 'hold' if not f else 'FAIL %d: %s' % (len(f), '; '.join(f[:10]) + (' ...' if len(f) > 10 else ''))))
            if judged:
                state[lv].append('void' if isvoid else 'fail' if f else 'hold')
    if wrong:
        p('WRONG: %d: %s' % (len(wrong), wrong[:4]))
    vs = []
    for lv in LEVELS:
        s = state[lv]
        v = '-' if not s else 'DELETE' if wrong or 'fail' in s else 'VOID' if 'void' in s else 'KEEP'
        vs.append('%s=%s' % (lv, v))
    return out + ['VERDICT ' + ' '.join(vs) + (' answers differ %d' % len(wrong) if wrong else '')], slower


SLOWCOLS = 'box\tcell\tlevel_row\tid\tcls\tband\tshape\ttext\tratio_or_delta\tfunc\tunit\tnull\toff_ins/taken/miss\ton_ins/taken/miss'


def fake(kind, rounds=5, box='Linux-x86_64', cell='gcc-15-O2-x86-64-v3'):
    import random
    r = random.Random(7); cc, lv, tg = cell.split('-O')[0], 'O' + cell.split('-O')[1].split('-')[0], cell.split('-', 3)[3]
    census = [dict(box=box, compiler=cc, level=lv, target=tg, id='p%d' % k, code_moved='y', vec_off='n:0', vec_on='y:4',
                   token='walk-vector@w32+w16' if k % 2 else 'walk-vector@w16', cls='eq3', band='3', shape='one', d='0') for k in range(40)]
    res = []
    for x in census:
        for t in RATIO + SHORT:
            for a in 'ONFP':
                q = 0.5 if a == 'N' else 1.0
                if a == 'N' and kind == 'worst' and x['id'] == 'p3' and t == 'gap8':
                    q = 1.2
                if a == 'N' and kind == 'pooled' and t in KINDS['natural']:
                    q = 1.01
                if a == 'N' and kind == 'short' and t == 'short15':
                    q = 1.0; d = 9.0
                else:
                    d = 0.0
                for k in range(rounds - (1 if kind == 'missing' and x['id'] == 'p0' and a == 'N' and t == 'prose' else 0)):
                    s = .3 if kind == 'noisy' and a == 'P' else .002
                    v = (40.0 * q + d if t in SHORT else 2.0 * q) * r.gauss(1, s)
                    h = 'ff' if kind == 'wrong' and a == 'N' and t == 'log' else '00'
                    res.append('\t'.join([box, cell, str(k), x['id'], a, t, '1', '3', h, '9', '0', '%.4f' % v, '1', '1', '0', '1']))
    return census, res


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        W = dict(fast='VERDICT w32=KEEP w16=KEEP q16=-', worst='VERDICT w32=DELETE w16=KEEP', pooled='VERDICT w32=DELETE w16=DELETE',
                 short='VERDICT w32=DELETE w16=DELETE', wrong='VERDICT w32=DELETE w16=DELETE', noisy='VERDICT w32=VOID w16=VOID',
                 missing='VERDICT w32=VOID w16=VOID q16=VOID incomplete'); n = 0
        for k, w in W.items():
            o, s = judge(*fake(k), 5); g = o[-1].startswith(w); n += g; print(k, 'ok' if g else 'WRONG: ' + o[-1])
        o, s = judge(*fake('worst'), 5); g = any(x[3] == 'p3' and x[7] == 'gap8' for x in s); n += g; print('slower list', 'ok' if g else 'WRONG')
        o, s = judge(*fake('worst', box='Darwin-arm64', cell='clang-17-O2-armv8-a'), 5)
        g = o[-1].startswith('VERDICT w32=- w16=- q16=-'); n += g; print('reported-only cell', 'ok' if g else 'WRONG: ' + o[-1])
        print('u3time_ana selftest %d of %d' % (n, len(W) + 2)); sys.exit(n < len(W) + 2)
    import u2time_lib as L
    census, res, rounds, sl = L.read_pop(sys.argv[1]), open(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    o, s = judge(census, res, rounds)
    with open(sl, 'w') as f:
        f.write(SLOWCOLS + '\n' + ''.join('\t'.join(x) + '\n' for x in s))
    o[-1] += ' | slower cells %d: %s' % (len(s), sl)
    print('\n'.join(o))
