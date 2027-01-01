"""u3time: u3time_rule.md carried out. If the two differ, the rule file holds.
  python3 -I -B u3time_ana.py CENSUS.tsv RESULT.tsv ROUNDS SLOWER.tsv TEXTS.tsv > verdict.txt    env U3T_Q16=judge|report
  (beside SLOWER.tsv it writes slower_than_off.tsv: main's condition (b), R-8, every pattern slower at T than with SIMD off)
  python3 -I -B u3time_ana.py --conjoin VERDICT1.txt VERDICT2.txt ..    the row verdicts of a run's windows (rule "Verdict")
  python3 -I -B u3time_ana.py --selftest                                made-up figures, every outcome the rule names
The LAST line printed is the whole outcome: `VERDICT w32=.. w16=.. q16=.. | slower cells N: SLOWER.tsv`, each row KEEP, DELETE,
VOID, NONE (its verdict box ran and holds no judged mover: a population nobody counted, K35) or `-` (no cell of its verdict box
in this run). A cell is ON over THE YARDSTICK for one (box, compiler-level-target, pattern, text): the median over ROUNDS rounds
of each program's figure (cycles a byte where the counters run, else ns; a call for the short texts, read as ON minus the
yardstick a call, never a ratio). The arms are the census's letters: O OFF (timed, the gain STATED against it: main's
condition (a), R-8), Y the yardstick (T without the rows, `--memfn=no-walk-vector` at T, judged: review r424 MEASURE-2, R-8), N ON, F FUNC (reported, against OFF, whose text it is), P Y2 (the null). Completeness is read
from the CENSUS movers and TEXTS.tsv, never from the keys the result holds (r424 MEASURE-5). U3T_Q16 (rule open choice 4; r424
MEASURE-8) says whether the Mac's gcc cells judge walk-vector-q16 (`judge`, reading (yes)) or are reported (`report`, reading
(no), the default until the owner answers); the mode is printed."""
import collections, math, os, re, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

KINDS = {'none': ('none',), 'natural': ('prose', 'log', 'source', 'records'), 'packed': ('dense', 'near', 'alt'),
         'gaps': ('gap8', 'gap24', 'gap100')}
RATIO = tuple(t for v in KINDS.values() for t in v); SHORT = ('short15', 'short63', 'short255')
G1, G2A, G2B, NULLMAX = 1.00, 1.10, 1.02, 0.05
SLACK = {'cy': 5.0, 'ns': 2.0}; CELLSLACK = {'cy': 20.0, 'ns': 8.0}
LEVELS = ('w32', 'w16', 'q16')
LV_TARGET = {'w32': 'x86-64-v3', 'w16': 'x86-64', 'q16': 'armv8-a'}   # each row's verdict box is its own window's target
ARMS = 'OYNFP'
CELL = re.compile(r'^(?P<cc>.*)-(?P<lev>O\d)-(?P<t>[^O].*)$')
# THE WINDOW CONJUNCTION (rule "Verdict"; R-6 item 8, r424 MEASURE-4): a row's verdict over its windows' lines, first that holds
CONJ = ('DELETE', 'VOID', 'NONE', 'KEEP')
gm = lambda x: math.exp(sum(map(math.log, x)) / len(x)) if x else float('nan')


def level_row(tok):
    """the level row a mover belongs to: its token's TOP level (w32+w16 is w32's)"""
    v = tok.split('@', 1)[1] if '@' in tok else ''
    return v.split('+')[0] if v else None


def verdict_cell(box, cell, lv, q16):
    """is (box, cell) a verdict cell of level row lv? w32: the Linux x86 box's x86-64-v3 cells; w16: its x86-64 cells; q16:
    the Mac's gcc cells at armv8-a under U3T_Q16=judge only (open choice 4), Apple clang reported (D147 add. 8.2)"""
    m = CELL.match(cell)
    if not m or m.group('t') != LV_TARGET[lv]:
        return False
    if lv in ('w32', 'w16'):
        return box == 'Linux-x86_64'
    return q16 == 'judge' and box == 'Darwin-arm64' and m.group('cc').startswith('gcc-')


def conjoin(vals):
    """one row's verdict over its windows' values (CONJ's order; `-` is the identity)"""
    return next((c for c in CONJ if c in vals), '-')


def judge(census, res, rounds, texts, q16='report'):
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
    C = {}; cells = set()
    for c in census:
        bc = (c['box'], '%s-%s-%s' % (c['compiler'], c['level'], c['target'])); cells.add(bc)
        if c['code_moved'] == 'y':
            C[(*bc, c['id'])] = c
    out = [('U3T_Q16=%s: walk-vector-q16 is %s (u3time_rule.md open choice 4)'
            % (q16, 'JUDGED by the Mac gcc cells, reading (yes)' if q16 == 'judge' else 'REPORTED only, reading (no)'))]
    p = out.append; slower = []; offslow = []
    wrong = ['answers differ %s %s %s' % (b, i, t) for (b, i, t), h in H.items() if len(h) > 1]
    wrong += [x for x in red if x.startswith('flag') and int(x.split()[1]) & 2]
    red = [x for x in red if not x.startswith('flag') or int(x.split()[1]) & 1]
    # COMPLETENESS from the census movers and texts.tsv: every (mover, text, arm) at ROUNDS figures
    short = []
    for (b, cell, i) in sorted(C):
        if not texts.get(i):
            short.append('no texts %s %s' % (cell, i)); continue
        short += ['rounds %d of %d %s %s %s %s' % (len(V.get((b, cell, i, t, a), ())), rounds, cell, i, t, a)
                  for t in texts[i] for a in ARMS if len(V.get((b, cell, i, t, a), ())) != rounds]
    if short or red:
        why = (short + red)[:3]; p('VOID: the run is incomplete: %d: %s' % (len(short) + len(red), why))
        return out + ['VERDICT ' + ' '.join('%s=VOID' % lv for lv in LEVELS) + ' incomplete (%s)' % why[0]], slower, offslow
    med = {k: st.median(x[0] for x in v) for k, v in V.items()}; unit = {k[:2]: v[0][1] for k, v in V.items()}
    state = {lv: [] for lv in LEVELS}           # per level row: 'hold' / 'fail' / 'void' / 'none' per verdict cell
    for bc in sorted(cells):
        b, cell = bc; u = unit.get(bc, 'ns')
        I = sorted(i for (b2, c2, i) in C if (b2, c2) == bc)
        rt = lambda i, t, a='N', o='Y': med[(b, cell, i, t, a)] / med[(b, cell, i, t, o)] \
            if (b, cell, i, t, a) in med and (b, cell, i, t, o) in med else None
        dl = lambda i, t, a='N', o='Y': med[(b, cell, i, t, a)] - med[(b, cell, i, t, o)] \
            if (b, cell, i, t, a) in med and (b, cell, i, t, o) in med else None
        nl = {}
        for t in RATIO:
            x = sorted(abs(math.log(v)) for i in I if (v := rt(i, t, 'P')))
            if x:
                nl[t] = math.exp(x[min(len(x) - 1, int(.95 * len(x)))]) - 1
        band = {}
        for t in SHORT:
            x = sorted(abs(v) for i in I if (v := dl(i, t, 'P')) is not None)
            band[t] = x[min(len(x) - 1, int(.95 * len(x)))] if x else 0.0
        # main's condition (b), R-8: every pattern slower at T (ON, what -fmemfn-simd=T ships) than with SIMD off, past the
        # null, by name; it judges the OPTION, never the rows' KEEP/DELETE
        for i in I:
            pe = C[b, cell, i]
            for t in RATIO:
                if (v := rt(i, t, 'N', 'O')) and v > 1 + nl.get(t, 0):
                    offslow.append((b, cell, i, pe['src'], pe['cls'], pe['shape'], pe['token'], t, '%.4f' % v, u))
            for t in SHORT:
                if (v := dl(i, t, 'N', 'O')) is not None and v > band[t]:
                    offslow.append((b, cell, i, pe['src'], pe['cls'], pe['shape'], pe['token'], t, '%+.3f' % v, u + '/call'))
        p('== %s %s: %d movers, %s; null 95th pct: %s; short bands %s' % (b, cell, len(I), 'cycles' if u == 'cy' else 'ns',
          ' '.join('%s %.1f%%' % (t, 100 * v) for t, v in nl.items()), ' '.join('%s %.2f' % kv for kv in band.items())))
        # VOID's SCOPE is the cell (its null is the cell's), on the RATIO texts; a short text's null is its band, which the S
        # marks add, so a short text never voids (rule "One figure and the null")
        isvoid = bool(nl) and max(nl.values()) > NULLMAX
        if isvoid:
            p('  VOID: the null is over 5 %% (%s)' % ','.join(t for t, v in nl.items() if v > NULLMAX))
        for lv in LEVELS:
            J = [i for i in I if level_row(C[b, cell, i]['token']) == lv and C[b, cell, i]['src'] != 'bench']
            BN = [i for i in I if level_row(C[b, cell, i]['token']) == lv and C[b, cell, i]['src'] == 'bench']
            judged = verdict_cell(b, cell, lv, q16); f = []
            if judged and not J:
                state[lv].append('none'); p('  %s NONE: a verdict cell with no judged mover' % lv)
            G = {'all': J, 'yardstick-vectorized': [i for i in J if int(C[b, cell, i]['vec_y'].split(':')[1]) > 0],
                 'pragma-moved (OFF != Y)': [i for i in J if C[b, cell, i]['y_moved'] == 'y']}
            for key in ('cls', 'band', 'shape'):
                for v in sorted({C[b, cell, i][key] for i in J}):
                    G['%s %s' % (key, v)] = [i for i in J if C[b, cell, i][key] == v]
            G['d>0'] = [i for i in J if C[b, cell, i]['d'] not in ('0', '-')]
            G['bench (reported, never judged)'] = BN
            for g, K in G.items():
                if not K:
                    continue
                fig = lambda a, o: ' '.join('%s %.3f' % (k, gm([v for i in K for t in ts if (v := rt(i, t, a, o))]))
                                            for k, ts in KINDS.items() if any(rt(i, t, a, o) for i in K for t in ts))
                sd = ' '.join('%s %+.2f' % (t, st.median(x)) for t in SHORT if (x := [v for i in K if (v := dl(i, t)) is not None]))
                sz = [(int(C[b, cell, i]['size_on']), int(C[b, cell, i]['size_y'])) for i in K]
                p('  %s %-24s n %3d  ON/Y %s | ON/OFF %s | FUNC/OFF %s | OFF/Y %s | short ON-Y %s %s | size ON-Y median %+d B (x%.2f)'
                  % (lv, g, len(K), fig('N', 'Y'), fig('N', 'O'), fig('F', 'O'), fig('O', 'Y'), sd, u,
                     st.median(n - y for n, y in sz), st.median(n / y for n, y in sz if y > 0) if any(y > 0 for _, y in sz) else 0))
            if lv == 'w16':                    # the `+w16` rung's short calls at v3: REPORTED beside w16 (R-7 MEASURE-4)
                R = [i for i in I if '+w16' in C[b, cell, i]['token'] and C[b, cell, i]['src'] != 'bench']
                if R:
                    sd = ' '.join('%s %+.2f' % (t, st.median(x)) for t in SHORT if (x := [v for i in R if (v := dl(i, t)) is not None]))
                    p('  w16 +w16-rung (reported) n %3d  short ON-Y %s %s' % (len(R), sd, u))
            if not J:
                continue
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
                        k = (b, cell, i, t); xy, xn = (tuple(st.median(z) for z in zip(*X[(*k, a)])) for a in 'YN')
                        fr = rt(i, t, 'F', 'O')
                        slower.append((b, cell, lv, i, pe['cls'], pe['band'], pe['shape'], t, '%.4f' % v, '%.4f' % fr if fr else '-',
                                       u, '%.1f%%' % (100 * nl.get(t, 0)), '%.2f/%.2f/%.4f' % xy, '%.2f/%.2f/%.4f' % xn))
                for t in SHORT:
                    d = dl(i, t)
                    if d is None:
                        continue
                    if d > band[t] + CELLSLACK[u]:
                        f.append('S-cell %+.2f %s %s' % (d, i, t))
                    if d > band[t]:
                        fd = dl(i, t, 'F', 'O')
                        slower.append((b, cell, lv, i, pe['cls'], pe['band'], pe['shape'], t, '%+.3f' % d, '%+.3f' % fd if fd is not None else '-',
                                       u + '/call', '%.3f' % band[t], '-', '-'))
            # main's condition (a), R-8 (D210's last sentence): the gain STATED against OFF, beside the judged figure
            p('  %s gain vs OFF (stated, never judged): ON/OFF %s | short ON-OFF %s %s' % (lv, ' '.join(
                '%s %.3f' % (k, gm(x)) for k, ts in KINDS.items() if (x := [v for i in J for t in ts if (v := rt(i, t, 'N', 'O'))])),
                ' '.join('%s %+.2f' % (t, st.median(x)) for t in SHORT if (x := [v for i in J if (v := dl(i, t, 'N', 'O')) is not None])), u))
            tag = 'verdict' if judged else 'reported'
            p('  %s marks (%s): %s' % (lv, tag, 'hold' if not f else 'FAIL %d: %s' % (len(f), '; '.join(f[:10]) + (' ...' if len(f) > 10 else ''))))
            if judged:
                # a void cell's marks are not read (its figures are within the noise); a fail in a cell whose null holds
                # is a measured loss no other cell's noise can clear: DELETE wins over VOID across cells
                state[lv].append('void' if isvoid else 'fail' if f else 'hold')
    if wrong:
        p('WRONG: %d: %s' % (len(wrong), wrong[:4]))
    vs = []
    for lv in LEVELS:
        s = state[lv]
        v = '-' if not s else 'DELETE' if wrong or 'fail' in s else 'VOID' if 'void' in s else 'KEEP' if 'hold' in s else 'NONE'
        vs.append('%s=%s' % (lv, v))
    return out + ['VERDICT ' + ' '.join(vs) + (' answers differ %d' % len(wrong) if wrong else '')], slower, offslow


OFFCOLS = 'box\tcell\tid\tsrc\tcls\tshape\ttoken\ttext\tratio_or_delta (ON/OFF)\tunit'
SLOWCOLS = ('box\tcell\tlevel_row\tid\tcls\tband\tshape\ttext\tratio_or_delta (ON/Y)\tfunc (FUNC/OFF)\tunit\tnull'
            '\tyardstick_ins/taken/miss\ton_ins/taken/miss')
TOKS = {'x86-64-v3': ('walk-vector@w32+w16', 'walk-vector@w32'), 'x86-64': ('walk-vector@w16',) * 2,
        'armv8-a': ('walk-vector@q16',) * 2}


def fake(kind, rounds=5, cells=(('Linux-x86_64', 'gcc-15-O2-x86-64-v3'), ('Linux-x86_64', 'gcc-15-O2-x86-64')), kt='x86-64-v3'):
    """made-up census, result and texts for one outcome `kind`; a planted effect applies at target kt (or every target)"""
    import random
    r = random.Random(7); census = []; res = []; texts = {}
    for box, cell in cells:
        m = CELL.match(cell); tg = m.group('t')
        for k in range(40):
            census.append(dict(box=box, compiler=m.group('cc'), level=m.group('lev'), target=tg, id='p%d' % k,
                               src='bench' if kind == 'bench' and k >= 30 else 'new', code_moved='n' if kind == 'empty' else 'y',
                               y_moved='y', vec_off='n:0', vec_y='n:0', vec_on='y:4', token=TOKS[tg][k % 2], cls='eq3', band='3',
                               shape='one', d='0', size_off='1800', size_y='1810', size_on='3400'))
    for x in census:
        if x['code_moved'] != 'y':
            continue
        cell = '%s-%s-%s' % (x['compiler'], x['level'], x['target']); here = kt in (None, x['target'])
        texts[x['id']] = list(RATIO + SHORT)
        for t in RATIO + SHORT:
            if kind == 'missing-text' and x['id'] == 'p1' and t == 'log':
                continue
            if kind == 'missing-mover' and x['id'] == 'p2':
                continue
            for a in ARMS:
                q = 0.5 if a == 'N' else 1.0
                if a == 'N' and here and kind == 'worst' and x['id'] == 'p3' and t == 'gap8':
                    q = 1.2
                if a == 'N' and here and kind == 'pooled' and t in KINDS['natural']:
                    q = 1.01
                if a == 'N' and kind == 'bench' and x['src'] == 'bench':
                    q = 1.5
                if a == 'O' and kind == 'offslow' and x['id'] == 'p4':
                    q = 0.25                   # OFF twice as fast as ON at p4: slower at T than SIMD off, ON still beats Y
                d = 9.0 if a == 'N' and kind == 'short' and t == 'short15' else 0.0
                if d:
                    q = 1.0
                for k in range(rounds - (1 if kind == 'missing' and x['id'] == 'p0' and a == 'N' and t == 'prose' else 0)):
                    s = .3 if kind == 'noisy' and a == 'P' else .002
                    v = (40.0 * q + d if t in SHORT else 2.0 * q) * r.gauss(1, s)
                    h = 'ff' if kind == 'wrong' and a == 'N' and t == 'log' else '00'
                    res.append('\t'.join([x['box'], cell, str(k), x['id'], a, t, '1', '3', h, '9', '0', '%.4f' % v, '1', '1', '0', '1']))
    return census, res, texts


def selftest():
    W = dict(fast='VERDICT w32=KEEP w16=KEEP q16=-', worst='VERDICT w32=DELETE w16=KEEP', pooled='VERDICT w32=DELETE w16=KEEP',
             short='VERDICT w32=DELETE w16=DELETE', wrong='VERDICT w32=DELETE w16=DELETE', noisy='VERDICT w32=VOID w16=VOID',
             missing='VERDICT w32=VOID w16=VOID q16=VOID incomplete', bench='VERDICT w32=KEEP w16=KEEP q16=-',
             empty='VERDICT w32=NONE w16=NONE q16=-')
    W['missing-text'] = W['missing-mover'] = W['missing']
    n = tot = 0

    def J(f, **kw):
        c, r, x = f
        return judge(c, r, 5, x, **kw)[:2]

    def t(name, g, got=''):
        nonlocal n, tot
        tot += 1; n += bool(g); print(name, 'ok' if g else 'WRONG: ' + got)
    for k, w in W.items():
        o, s = J(fake(k)); t(k, o[-1].startswith(w), o[-1])
    o, s = J(fake('worst')); t('slower list', any(x[3] == 'p3' and x[7] == 'gap8' for x in s))
    so = judge(*fake('offslow')[:2], 5, fake('offslow')[2])[2]
    t('slower than OFF listed (R-8 (b))', so and all(x[2] == 'p4' for x in so) and any(x[7] == 'prose' for x in so), repr(so[:2]))
    o = judge(*fake('offslow')[:2], 5, fake('offslow')[2])[0]
    t('slower than OFF never judges the rows', o[-1].startswith('VERDICT w32=KEEP w16=KEEP'), o[-1])
    t('gain vs OFF stated (R-8 (a))', any(' gain vs OFF (stated' in l for l in o))
    t('bench group reported', any('bench (reported, never judged)' in l for l in J(fake('bench'))[0]))
    t('+w16 rung reported', any(l.startswith('  w16 +w16-rung (reported)') for l in J(fake('fast'))[0]))
    mac = (('Darwin-arm64', 'gcc-16.1.0-O2-armv8-a'), ('Darwin-arm64', 'clang-17-O2-armv8-a'))
    o, s = J(fake('worst', cells=mac, kt=None), q16='judge'); t('q16 judge', o[-1].startswith('VERDICT w32=- w16=- q16=DELETE'), o[-1])
    o, s = J(fake('worst', cells=mac, kt=None), q16='report'); t('q16 report', o[-1].startswith('VERDICT w32=- w16=- q16=-'), o[-1])
    t('mode printed', o[0].startswith('U3T_Q16=report'))
    o, s = J(fake('worst', cells=(('Darwin-arm64', 'clang-17-O2-armv8-a'),), kt=None), q16='judge')
    t('reported-only cell', o[-1].startswith('VERDICT w32=- w16=- q16=-'), o[-1])
    for vals, want in ((('KEEP', '-'), 'KEEP'), (('VOID', 'KEEP'), 'VOID'), (('DELETE', 'VOID'), 'DELETE'), (('-', '-'), '-'),
                       (('NONE', '-'), 'NONE'), (('KEEP', 'NONE'), 'NONE')):
        t('conjoin %s' % '+'.join(vals), conjoin(vals) == want, conjoin(vals))
    print('u3time_ana selftest %d of %d' % (n, tot)); return n == tot


def conjoin_files(paths):
    rows = collections.defaultdict(list)
    for pth in paths:
        last = [l for l in open(pth) if l.startswith('VERDICT ')]
        if not last:
            sys.exit('u3time_ana --conjoin: %s has no VERDICT line' % pth)
        for lv, v in re.findall(r'\b(w32|w16|q16)=([A-Z]+|-)', last[-1].split('|')[0]):
            rows[lv].append(v)
    print('VERDICT ' + ' '.join('%s=%s' % (lv, conjoin(rows[lv])) for lv in LEVELS) + ' (conjunction of %d windows)' % len(paths))


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if selftest() else 1)
    if sys.argv[1] == '--conjoin':
        conjoin_files(sys.argv[2:]); sys.exit(0)
    import u2time_lib as L
    q16 = os.environ.get('U3T_Q16', 'report')
    if q16 not in ('judge', 'report'):
        sys.exit('u3time_ana: U3T_Q16 is judge or report, not %r' % q16)
    census, res, rounds, sl = L.read_pop(sys.argv[1]), open(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    texts = {}
    for l in open(sys.argv[5]):
        f = l.rstrip('\n').split('\t')
        if len(f) == 2:
            texts[f[0]] = [x.split('/')[-1] for x in f[1].split()]
    o, s, so = judge(census, res, rounds, texts, q16)
    with open(sl, 'w') as f:
        f.write(SLOWCOLS + '\n' + ''.join('\t'.join(x) + '\n' for x in s))
    slo = os.path.join(os.path.dirname(os.path.abspath(sl)), 'slower_than_off.tsv')
    with open(slo, 'w') as f:
        f.write(OFFCOLS + '\n' + ''.join('\t'.join(x) + '\n' for x in so))
    o[-1] += ' | slower cells %d: %s | slower than OFF %d: %s' % (len(s), sl, len(so), slo)
    print('\n'.join(o))
