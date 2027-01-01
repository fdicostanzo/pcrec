"""placed: the verdict by PLACED_RULE.md.   ana.py verdict OUT [CELLS.tsv]      ana.py selftest OUT SCRATCH   made-up cycles on OUT's population, through the same files; SCRATCH fresh
Classes, marks and verdict are ../freshtext_evidence/ana.py's own code. New: the reader of a run of twelve placements, which refuses arms that were not at every offset equally often, and the cost by offset."""
import sys, os, glob, json, random, collections, importlib.util, statistics as st, contextlib, io
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('fresh_ana', H + '/../freshtext_evidence/ana.py'); FA = importlib.util.module_from_spec(_s); _s.loader.exec_module(FA)
LAY = 12; OFF = (0, 16, 32, 48); med = FA.med; X = {}
SINGLE = (r'(*UCP)^\s+$', r'^(\s+)*$', r'(?i:\G)*', r'(?m)^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)', r'(?i)^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)')
def load(O):
    global X
    X = FA.population(O); off = collections.defaultdict(dict); raw = collections.defaultdict(dict)
    for l in open(O + '/offsets.tsv'): n, a, j, k = l.split('\t'); off[int(n), a[1:]][int(j)] = int(k)
    uneven = [(n, a, sorted(collections.Counter(off[n, a].values()).items())) for n, x in X.items() for a in (p[1:] for p in x['bytes']) if collections.Counter(off[n, a].values()) != {k: LAY // 4 for k in OFF}]
    for g in sorted(glob.glob(O + '/raw.*.tsv')):
        for l in open(g): n, z, a, *v, j = l.rstrip('\n').split('\t'); raw[int(n), z, a[1:]][int(j)] = [float(q) for q in v]
    want = {(n, z, p[1:]) for n, x in X.items() for z in x['len'] for p in x['bytes']}; short = [k for k in want if sorted(raw.get(k, ())) != list(range(LAY))]
    print('arm-cells %d of %d, without twelve placements: %d; arms not at every offset equally often: %d %s' % (len(raw), len(want), len(short), len(uneven), uneven[:5]))
    if short or uneven or set(raw) != want: print('THE RUN IS NOT WHOLE OR NOT PLACED EVENLY: no verdict'); sys.exit(1)
    C = []
    for n, z in sorted({k[:2] for k in want}):
        v = {a: raw[n, z, a] for a in FA.ARMS if (n, z, a) in raw}; r = FA.row(X[n], z, {a: [st.median(q[i] for q in t.values()) for i in range(3)] for a, t in v.items()}); r['at'] = {a: {k: st.median(q[0] for j, q in t.items() if off[n, a][j] == k) for k in OFF} for a, t in v.items()}
        for a, b in (('m', 'b'), ('n', 'c')): r['at'].setdefault(a, r['at'][b])
        C.append(r)
    return C
def table(name, v, s, say=print):
    """main and the new text by offset, each less main over all placements; the offsets where the new text breaks the marks of a LOSS (over 2 % and over the noise) or the one in cycles"""
    tw = FA.TW[s][1][1]; at = lambda a, k: med(v, lambda r: r['at'][a][k] - r['cyc_t']); part = lambda k: med(v, lambda r: r['at'][s][k] / r['cyc_t'] - 1); loss = []; small = []; nz = []
    for k in OFF:
        gap = lambda f: max(med(v, lambda r: f(r['at'][a][k], r['at'][b][k])) for a, b in FA.TW[s]); nd = gap(lambda a, b: abs(a - b)); nq = gap(lambda a, b: abs(a / b - 1)); nz.append(nd)
        if part(k) > max(.02, nq): loss.append(k)
        elif at(s, k) > max(.5, nd): small.append(k)
    w = 'LOSS at every offset' if len(loss) == 4 else 'LOSS at %s only' % ', '.join(map(str, loss)) if loss else 'loss under 2 %% at %s' % ', '.join(map(str, small)) if small else 'no loss'
    f = lambda a: ' '.join('%+7.1f' % at(a, k) for k in OFF); own = len({r['n'] for r in v}); keep = lambda a: sum(X[n]['align'][('Z' + a) if 'Z' + a in X[n]['align'] else {'m': 'Zb'}[a]][1] > 0 for n in {r['n'] for r in v})
    say('  %-44s %4d cells  main %8.1f | main %s | new %s | its twin %s | noise %s | kept on its line: main %d, new %d of %d | %s' % (name[:44], len(v), med(v, lambda r: r['cyc_t']), f('t'), f(s), f(tw), ' '.join('%4.1f' % q for q in nz), keep('t'), keep(s), own, w)); return loss, small
def tables(C, say=print):
    """the cost by offset; returns {(arm, name): (the offsets with a LOSS, those with a loss under 2 %)}"""
    corpus = [r for r in C if r['pop'] == 'corpus' or FA.is13(r)]; rest = [r for r in C if r['pop'] != 'corpus']; short = lambda r: r['ins_t'] <= 45; lists = [r for r in rest if r['pop'].startswith('word lists')]; out = {}
    for s, who in (('b', 'UNIT C'), ('m', 'UNIT C WITH THE MEND')):
        say('\n%s, BY OFFSET: cycles a call, less main over all placements; the offset is the placed functions\', 0 16 32 48; word lists, split classes and single cells are shown, and are no part of the verdict' % who)
        G = []; cls = list(FA.A.classes(corpus))
        for k, v in cls:
            if ' ' not in k or FA.ask(v, s)[0] != 'holds': G.append(('corpus ' + k, v))
        for e in ('vm', 'dfa'): G.append(('corpus states=4-9 short=1, ' + e, [r for r in corpus if 4 <= r['states'] < 10 and short(r) and r['engine'] == e]))
        G += [('kind: ' + k, [r for r in rest if r['pop'] == k]) for k in dict.fromkeys(r['pop'] for r in rest)] + [('word lists, texts ' + z, [r for r in lists if r['kind'] == z]) for z in dict.fromkeys(r['kind'] for r in lists)]
        for k, v in G:
            if v: out[s, k] = table(k, v, s, say)
        say('  asked as a class, over all placements (not in the verdict):')
        for k, v in G:
            if v and (k.startswith('word lists, ') or ', ' in k and k.startswith('corpus states')): say(FA.line(k, v, s))
        say('  the single cells that 112 called worse:')
        for p in SINGLE:
            v = [r for r in C if r['pattern'] == p]
            if not v: say('  %s: NOT IN THIS RUN' % p)
            for r in v: n = '%s %s' % (r['kind'], ('/' + r['flags'] + '/ ' if r['flags'] else '') + p); out[s, n] = table(n, [r], s, say); say('      wrong guesses %.2f to %.2f, instructions %.0f to %.0f; new over all placements %.1f, main\'s twin %.1f, new\'s twin %.1f' % (r['wrong_t'], r['wrong_' + s], r['ins_t'], r['ins_' + s], r['cyc_' + s], r['cyc_u'], r['cyc_' + FA.TW[s][1][1]]))
    return out
def main(O, fn=None): FA.load = lambda O: C; C = load(O); FA.main(O, fn); tables(C)
def selftest(O, D):
    bad = FA.selftest(O); P = FA.population(O); R = random.Random(2); J = open(O + '/offsets.tsv').read(); off = {(int(n), a, int(j)): int(k) for n, a, j, k in (l.split('\t') for l in J.splitlines())}; base = {(n, z): R.uniform(30, 400) for n, x in P.items() for z in x['len']}
    lists = lambda x: x['kind'].startswith('word lists'); one = lambda x: x['k'][1] == SINGLE[0]
    def case(name, where, cost, offsets=J):
        """one run's files with made-up cycles: new = 0.8 of main, but `cost(offset)` of it on the patterns `where`"""
        d = D + '/' + name.replace(' ', '_').replace(',', ''); os.makedirs(d); json.dump(list(P.values()), open(d + '/pop.json', 'w')); open(d + '/offsets.tsv', 'w').write(offsets)
        with open(d + '/raw.0.tsv', 'w') as w:
            for (n, z), t in base.items():
                for p in P[n]['bytes']:
                    for j in range(LAY): m = 1 if p in ('Zt', 'Zu') else cost(off[n, p, j]) if where(P[n]) else .8; w.write('%d\t%s\t%s\t%.2f\t%.2f\t1.000\t1.00\t%d\n' % (n, z, p, t * m * (1 + R.gauss(0, .004)), t, j))
        return d
    def told(name, ok, what):
        nonlocal bad; bad += not ok; print('PLANT %s: %s%s' % (name, what, '' if ok else '   NOT AS WANTED'))
    quiet = lambda f: contextlib.redirect_stdout(f); kind = 'kind: word lists behind a free run'
    for name, where, cost, key, want in (('word lists lose 20 % at offset 48 only', lists, lambda k: 1.2 if k == 48 else .8, kind, [48]), ('word lists lose 20 % at every offset', lists, lambda k: 1.2, kind, list(OFF)),
                                         ('nothing loses', lists, lambda k: .8, kind, []), ('one pattern loses at 16 and 32 only', one, lambda k: 1.1 if k in (16, 32) else .8, 'M ' + '/u/ ' + SINGLE[0], [16, 32])):
        with quiet(io.StringIO()): T = tables(load(case(name, where, cost)))
        got = T['b', key][0]; others = sum(bool(v[0]) for (s, k), v in T.items() if s == 'b' and 'word' not in k and 'free run' not in k and SINGLE[0] not in k); told(name, got == want and not others, 'LOSS at %s; other lines with a loss %d' % (got, others))
    # an arm that stands across a line all the time: unit C's text at 48 in every placement of one pattern, and dearer there
    n = next(n for n, x in P.items() if one(x)); pinned = ''.join('%d\t%s\t%d\t%d\n' % (i, a, j, 48 if (i, a) == (n, 'Zb') else k) for (i, a, j), k in off.items()); f = io.StringIO(); code = 0
    try:
        with quiet(f): load(case('unit C pinned at 48 on one pattern', one, lambda k: 1.2, pinned))
    except SystemExit as e: code = e.code
    told('unit C pinned at 48 on one pattern', code == 1 and "(%d, 'b', [(48, 12)])" % n in f.getvalue(), 'refused, exit %s: %s' % (code, f.getvalue().split('\n')[0]))
    print('selftest', 'FAILS' if bad else 'holds'); return bool(bad)
if __name__ == '__main__': sys.exit(selftest(*sys.argv[2:4]) if sys.argv[1] == 'selftest' else main(*sys.argv[2:]))
