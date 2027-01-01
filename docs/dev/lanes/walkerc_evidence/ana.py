"""walkerc: the verdict by VERDICT_RULE.md.   ana.py cells OUTDIR CELLS.tsv [again.tsv]     ana.py gate CELLS.tsv [--selftest]
The statistics are ../onewriter2_evidence/ana.py's own (classes, bands, the 13 cells); here are this run's arms and the two populations."""
import sys, os, glob, json, collections, importlib.util, statistics as st
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('ow2', H + '/../onewriter2_evidence/ana.py'); A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
COL = 'n flags pattern pop engine start stay ways states classes bynext kind len'.split(); ARMS = 'tub'; TEXT = ('flags', 'pattern', 'pop', 'engine', 'start', 'kind')
def cells(O, fn, src='raw.*.tsv'):
    X = {x['n']: x for x in json.load(open(O + '/pop.json')) if 'bad' not in x}; raw = collections.defaultdict(list)
    for l in (l for g in sorted(glob.glob(O + '/' + src)) for l in open(g)): n, k, a, j, *v = l.split('\t'); raw[int(n), k, a[1:]].append([float(z) for z in v])
    with open(fn, 'w') as w:
        w.write('\t'.join(COL + [f + '_' + a for f in ('cyc', 'ins', 'wrong') for a in ARMS] + ['spread_t', 'spread_b'] + [f + '_' + a for f in ('obj', 'text', 'bytes') for a in ARMS]) + '\n')
        for (n, k) in sorted({q[:2] for q in raw}):
            x = X[n]; m = lambda a, i: st.median(z[i] for z in raw[n, k, a]); sp = lambda a: max(z[0] for z in raw[n, k, a]) - min(z[0] for z in raw[n, k, a])
            w.write('\t'.join(map(str, [n, x['k'][0], json.dumps(x['k'][1]), x['kind']] + [x[c] for c in COL[4:11]] + [k, x['len'][k]] + ['%.2f' % m(a, i) for i in (0, 1, 2) for a in ARMS] + ['%.1f' % sp('t'), '%.1f' % sp('b')] + [x[f]['Z' + a] for f in ('obj', 'text', 'bytes') for a in ARMS])) + '\n')
def load(fn):
    h, *L = open(fn).read().split('\n'); h = h.split('\t'); out = [dict(zip(h, l.split('\t'))) for l in L if l]
    for r in out:
        for q in r:
            if q not in TEXT: r[q] = float(r[q])
    return out
def shape13(r): return r['kind'] == 'L' and r['ins_t'] <= 45 and r['engine'] == 'vm'
def kinds(C, say):
    """the KINDS part: shape-13 cells by themselves, the rest by the old marks, each kind of pattern a class of any size"""
    v = [r for r in C if shape13(r)]; C = [r for r in C if not shape13(r)]; ok = A.rule(C, 'b', say)[0]
    if v: d = A.over(v, 'b'); say('short failing calls on VM artifacts: %d, %+.2f cycles over the twin\'s, limit %.1f -> %s' % (len(v), d, A.LIMIT13, 'holds' if d <= A.LIMIT13 else 'FAILS')); ok &= d <= A.LIMIT13
    for k in dict.fromkeys(r['pop'] for r in C):
        v = [r for r in C if r['pop'] == k]; d, q = A.over(v, 'b'), A.over(v, 'b', A.part); good = d <= .5 and q <= .02; ok &= good
        say('   %-42s %4d cells, today %8.1f, new %8.1f, %+8.2f cycles, %+6.1f %% over the twin\'s -> %s' % (k, len(v), st.median(r['cyc_t'] for r in v), st.median(r['cyc_b'] for r in v), d, 100 * q, 'holds' if good else 'FAILS'))
    return ok
def gate(fn, selftest):
    C = load(fn); corpus = [r for r in C if r['pop'] == 'corpus' or is13(r)]; rest = [r for r in C if r['pop'] != 'corpus']
    if selftest:
        t13 = {r['n'] for r in A.thirteen(corpus)}
        for name, f, x in (('2 cycles over the twin on the 13', lambda r: r['kind'] == 'L' and r['n'] in t13, lambda r: r['cyc_u'] + 2), ('1 cycle over the twin on the DFA cells of their class', lambda r: r['kind'] == 'L' and r['ins_t'] <= 45 and r['engine'] == 'dfa', lambda r: r['cyc_u'] + 1),
                           ('10 % where a state stays', lambda r: r['stay'] > 0, lambda r: r['cyc_t'] * 1.1)):
            for who, L, go in (('GATE', corpus, lambda D, s: A.rule(D, 'b', s, True)[0]), ('KINDS', rest, kinds)):
                if name[:2] in ('2 ', '1 ') and who == 'KINDS': continue     # the exception's two classes are the gate's
                D = [dict(r, cyc_b=x(r)) if f(r) else r for r in L]; print('PLANT %s, %s, %d cells: %s' % (name, who, sum(map(bool, map(f, L))), 'PASS' if go(D, lambda y: None) else 'NO'))
        return
    ok, w, l, worst = A.rule(corpus, 'b', gate=True); print('GATE', 'PASS' if ok else 'FAIL'); print('the classes nearest the mark:', ['%s (%d): %+.2f cycles, %+.1f %%' % (k, n, d, 100 * q) for q, d, k, n in worst[:6]])
    print('KINDS', 'PASS' if kinds(rest, print) else 'FAIL'); _, _, l2, _ = A.rule(rest, 'b', lambda y: None); print('worse cells, to be timed again:')
    for r in l + l2: print('  %d:%s %s %s %s today %.1f twin %.1f new %.1f cycles, instructions %.0f to %.0f, spread over placements %.0f and %.0f' % (r['n'], r['kind'], r['pop'], r['engine'], r['pattern'], r['cyc_t'], r['cyc_u'], r['cyc_b'], r['ins_t'], r['ins_b'], r['spread_t'], r['spread_b']))
    print('median cycles a unit, today / twin / new:')
    for k in ('M1', 'M', 'L', 'E', 'T'):
        v = [r for r in C if r['kind'] == k]
        if v: print('   %-2s %4d cells  ' % (k, len(v)) + '  '.join('%.1f' % st.median(r['cyc_' + a] for r in v) for a in ARMS) + '   instructions %.0f to %.0f' % tuple(st.median(r['ins_' + a] for r in v) for a in 'tb'))
_K13 = None
def is13(r):
    """one of the 13 cells' patterns, which this lane's own rows may hold as well"""
    global _K13
    if _K13 is None: _K13 = {(q['flags'], q['pattern']) for q in A.load(os.path.dirname(A.__file__) + '/cells.tsv') if q['n'] in A.VM13}
    return (r['flags'], r['pattern']) in _K13
if __name__ == '__main__':
    if sys.argv[1] == 'cells': cells(*sys.argv[2:5])
    else: gate(sys.argv[2], '--selftest' in sys.argv)
