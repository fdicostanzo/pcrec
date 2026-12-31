"""onewriter2: the verdict by VERDICT_RULE.md, from cells.tsv (written here from raw.tsv).   ana.py cells OUTDIR CELLS.tsv    ana.py verdict CELLS.tsv [--selftest]
   ana.py gate CELLS.tsv [--selftest]: the rule of unit C's gate as PROPOSED to the owner (r436 G3), copying as decided in the design's section 4: the frozen rule, but for one class"""
import sys, os, glob, json, collections, itertools, statistics as st
COL = 'n flags pattern engine start stay ways states classes bynext copy kind len'.split(); ARMS = 'tusn'
def cells(O, fn, src='raw.*.tsv'):
    X = {x['n']: x for x in json.load(open(O + '/pop.json')) if 'bad' not in x}; raw = collections.defaultdict(list)
    for l in (l for g in sorted(glob.glob(O + '/' + src)) for l in open(g)): n, k, a, j, *v = l.split('\t'); raw[int(n), k, a[1:]].append([float(z) for z in v])
    with open(fn, 'w') as w:
        w.write('\t'.join(COL + [f + '_' + a for f in ('cyc', 'ins', 'wrong') for a in ARMS] + ['spread_t', 'spread_s'] + ['obj_' + a for a in ARMS] + ['text_' + a for a in ARMS] + ['bytes_' + a for a in ARMS]) + '\n')
        for (n, k) in sorted({q[:2] for q in raw}):
            x = X[n]; m = lambda a, i: st.median(z[i] for z in raw[n, k, a]); sp = lambda a: max(z[0] for z in raw[n, k, a]) - min(z[0] for z in raw[n, k, a])
            row = [n, x['k'][0], json.dumps(x['k'][1])] + [x[c] for c in COL[3:11]] + [k, x['len'][k]] + ['%.2f' % m(a, i) for i in (0, 1, 2) for a in ARMS] + ['%.1f' % sp('t'), '%.1f' % sp('s')] + [x[f]['Z' + a] for f in ('obj', 'text', 'bytes') for a in ARMS]
            w.write('\t'.join(map(str, row)) + '\n')
def load(fn):
    h, *L = open(fn).read().split('\n'); h = h.split('\t'); out = []
    for l in L:
        if not l: continue
        r = dict(zip(h, l.split('\t')))
        for q in r:
            if q not in ('flags', 'pattern', 'engine', 'start', 'kind'): r[q] = float(r[q])
        out.append(r)
    return out
FACT = [('kind', lambda r: r['kind']), ('engine', lambda r: r['engine']), ('start', lambda r: 'one' if r['start'] != 'any' else 'any'), ('stay', lambda r: '0' if not r['stay'] else '1-9' if r['stay'] < 10 else '10+'),
        ('ways', lambda r: '0-2' if r['ways'] < 3 else '3' if r['ways'] < 4 else '4-5' if r['ways'] < 6 else '6+'), ('states', lambda r: '1-3' if r['states'] < 4 else '4-9' if r['states'] < 10 else '10+'),
        ('bynext', lambda r: str(int(r['bynext']))), ('short', lambda r: str(int(r['ins_t'] <= 45)))]
def classes(C):
    for m in (1, 2):
        for fs in itertools.combinations(FACT, m):
            g = collections.defaultdict(list)
            for r in C: g[' '.join('%s=%s' % (n, f(r)) for n, f in fs)].append(r)
            for k, v in g.items():
                if len(v) >= 20: yield k, v
# r436 G3: the 13 cells on VM artifacts of the class that failed, by their number in cells.tsv; found again in another run by flags and pattern, since a new corpus row moves the numbers
VM13 = (1025, 1073, 5855, 5857, 5858, 5860, 5861, 5862, 5863, 5864, 5865, 6011, 6035); LIMIT13 = 1.5; CLASS27 = 'kind=L short=1'
over = lambda v, s, f=lambda r, a: r['cyc_' + a] - r['cyc_t']: st.median(f(r, s) for r in v) - st.median(f(r, 'u') for r in v)      # the one statistic: the median of new less today, less the twin's
part = lambda r, a: (r['cyc_' + a] - r['cyc_t']) / r['cyc_t']
def thirteen(C):
    k = {(r['flags'], r['pattern']) for r in load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cells.tsv')) if r['n'] in VM13}; return [r for r in C if r['kind'] == 'L' and (r['flags'], r['pattern']) in k]
def rule(C, s='s', say=print, gate=False):
    c = lambda r, a: r['cyc_' + a]; p95 = sorted(abs(c(r, 'u') - c(r, 't')) / c(r, 't') for r in C)[int(.95 * len(C))]; band = lambda r: max(3, abs(c(r, 'u') - c(r, 't')), p95 * c(r, 't'))
    w = [r for r in C if c(r, s) - c(r, 't') < -band(r)]; l = [r for r in C if c(r, s) - c(r, 't') > band(r)]; tot = sum(max(-200, min(200, c(r, s) - c(r, 't'))) for r in C); one = len(w) >= 10 * len(l) and tot < 0 and w != []
    bad = []; n = 0; worst = []
    for k, v in classes(C):
        if gate and k == CLASS27: continue
        n += 1; d = st.median(c(r, s) - c(r, 't') for r in v) - st.median(c(r, 'u') - c(r, 't') for r in v); q = st.median((c(r, s) - c(r, 't')) / c(r, 't') for r in v) - st.median((c(r, 'u') - c(r, 't')) / c(r, 't') for r in v)
        worst.append((q, d, k, len(v)))
        if d > .5 or q > .02: bad.append((k, len(v), round(d, 2), round(100 * q, 1)))
    if gate:
        v = thirteen(C); d = over(v, s) if v else 0; say('the 13 cells on VM artifacts: %d found, %+.2f cycles over the twin\'s, limit %.1f -> %s' % (len(v), d, LIMIT13, 'holds' if len(v) == 13 and d <= LIMIT13 else 'FAILS'))
        if len(v) != 13 or d > LIMIT13: bad.append(('the 13', len(v), round(d, 2)))
        v = [r for r in C if r['kind'] == 'L' and r['ins_t'] <= 45 and r['engine'] == 'dfa']; d, q = (over(v, s), over(v, s, part)) if v else (9, 9); ok = d <= .5 and q <= .02
        say('the cells on DFA artifacts of the same class: %d, %+.2f cycles, %+.1f %% over the twin\'s, the old marks -> %s' % (len(v), d, 100 * q, 'holds' if ok else 'FAILS'))
        if not ok: bad.append(('the DFA cells of the class', len(v), round(d, 2), round(100 * q, 1)))
    say('cells %d, noise |u-t| median %.2f cycles, p95 %.1f %%; better %d, worse %d, summed %+.0f cycles -> part 1 %s' % (len(C), st.median(abs(c(r, 'u') - c(r, 't')) for r in C), 100 * p95, len(w), len(l), tot, 'holds' if one else 'FAILS'))
    say('classes asked %d, over the mark %d -> part 2 %s %s' % (n, len(bad), 'FAILS' if bad else 'holds', bad[:12])); worst.sort(reverse=True)
    return one and not bad, w, l, worst
def verdict(fn, selftest):
    C = load(fn)
    if selftest:
        for name, f in (('three or more ways', lambda r: r['ways'] >= 3), ('a state stays', lambda r: r['stay'] > 0), ('VM artifacts', lambda r: r['engine'] == 'vm'), ('calls under 26 cycles, 2.9 cycles', None)):
            D = [dict(r) for r in C]
            for r in D:
                if f and f(r): r['cyc_s'] = r['cyc_t'] * 1.1
                if not f and r['cyc_t'] < 26: r['cyc_s'] = r['cyc_t'] + 2.9
            print('PLANT %s:' % name); print('  ', 'PASS' if rule(D, say=lambda x: print('  ', x[:260]))[0] else 'NO')
        return
    ok, w, l, worst = rule(C); print('VERDICT', 'PASS' if ok else 'FAIL'); print('the classes nearest the mark:', ['%s (%d): %+.2f cycles, %+.1f %%' % (k, n, d, 100 * q) for q, d, k, n in worst[:6]])
    print('worse cells:'); [print('  %d:%s %s %s t %.1f u %.1f s %.1f n %.1f, instructions %.0f to %.0f, spread over placements t %.0f s %.0f' % (r['n'], r['kind'], r['engine'], r['pattern'], r['cyc_t'], r['cyc_u'], r['cyc_s'], r['cyc_n'], r['ins_t'], r['ins_s'], r['spread_t'], r['spread_s'])) for r in l]
    more = [r for r in C if r['ins_s'] > r['ins_t'] + .5]; print('cells with more instructions: %d of %d; instructions a unit, median of new over today %.2f' % (len(more), len(C), st.median(r['ins_s'] / r['ins_t'] for r in C)))
    for name, f in FACT[:8]: print('   by', name, dict(collections.Counter(f(r) for r in more)), 'of', dict(collections.Counter(f(r) for r in C)))
    print('median cycles a unit, today / again / new / new out of line:')
    for t, f in (('no state stays', lambda r: not r['stay']), ('a state stays', lambda r: r['stay'])):
        for k in ('M1', 'M', 'L', 'E', 'T'):
            v = [r for r in C if r['kind'] == k and f(r)]
            if v: print('   %-15s %-2s %4d cells  ' % (t, k, len(v)) + '  '.join('%.1f' % st.median(r['cyc_' + a] for r in v) for a in ARMS) + '   instructions %.0f to %.0f   wrong guesses %.2f to %.2f' % (*[st.median(r['ins_' + a] for r in v) for a in 'ts'], *[st.mean(min(50, r['wrong_' + a]) for r in v) for a in 'ts']))
    print('copying, where s and n differ:')
    for e in ('dfa', 'vm'):
        v = [r for r in C if r['engine'] == e and r['copy']]; one = list({r['n']: r for r in v}.values())
        print('   %s: %d cells, median s - n %+.2f cycles, summed (capped) %+.0f; %d patterns, object text s %+d against n, whole object %+d' % (e, len(v), st.median(r['cyc_s'] - r['cyc_n'] for r in v), sum(max(-200, min(200, r['cyc_s'] - r['cyc_n'])) for r in v), len(one), sum(r['text_s'] - r['text_n'] for r in one), sum(r['obj_s'] - r['obj_n'] for r in one)))
    P = list({r['n']: r for r in C}.values())
    for f in ('bytes', 'text', 'obj'):
        for a in 'sn': d = [r[f + '_' + a] - r[f + '_t'] for r in P]; print('size %-5s %s against today over %d patterns: today median %.0f; median %+.0f, least %+.0f, most %+.0f, grows on %d' % (f, a, len(P), st.median(r[f + '_t'] for r in P), st.median(d), min(d), max(d), sum(z > 0 for z in d)))
def gate(fn, selftest):
    C = [dict(r, cyc_b=r['cyc_n' if r['engine'] == 'dfa' else 'cyc_s']) for r in load(fn)]
    if not selftest: print('GATE', 'PASS' if rule(C, 'b', gate=True)[0] else 'FAIL'); return
    t13 = {r['n'] for r in thirteen(C)}
    for name, f, x in (('2 cycles over the twin on the 13', lambda r: r['kind'] == 'L' and r['n'] in t13, 2), ('1 cycle over the twin on the DFA cells of the class', lambda r: r['kind'] == 'L' and r['ins_t'] <= 45 and r['engine'] == 'dfa', 1)):
        D = [dict(r, cyc_b=r['cyc_u'] + x if f(r) else r['cyc_b']) for r in C]; print('PLANT %s:' % name); print('  ', 'PASS' if rule(D, 'b', lambda y: print('  ', y[:260]), True)[0] else 'NO')
if __name__ == '__main__':
    if sys.argv[1] == 'cells': cells(sys.argv[2], sys.argv[3], *(sys.argv[4:]))
    elif sys.argv[1] == 'gate': gate(sys.argv[2], '--selftest' in sys.argv)
    else: verdict(sys.argv[2], '--selftest' in sys.argv)
