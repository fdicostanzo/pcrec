"""freshtext: the verdict by FRESH_RULE.md.   ana.py verdict OUT [CELLS.tsv]   one line a class, then the verdict; the cells are written too      ana.py selftest OUT   made-up cycles on OUT's population"""
import sys, os, glob, json, random, collections, importlib.util, statistics as st
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('ow2', H + '/../onewriter2_evidence/ana.py'); A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
LIMIT13 = 1.5; ARMS = 'tubcmn'; _K13 = None
def population(O): return {x['n']: x for x in json.load(open(O + '/pop.json')) if 'bad' not in x}
def row(x, z, v):
    """a cell: the facts that classes() reads, and the arms' cycles, instructions, wrong guesses"""
    r = dict(n=x['n'], flags=x['k'][0], pattern=x['k'][1], pop=x['kind'], engine=x['engine'], start=x['start'], stay=x['stay'], ways=x['ways'], states=x['states'], bynext=x['bynext'], kind=z, moved=x['moved'])
    for a in ARMS:
        q = v.get(a) or v[{'m': 'b', 'n': 'c'}[a]]
        r['cyc_' + a], r['ins_' + a], r['wrong_' + a] = q
    return r
def load(O):
    X = population(O); raw = collections.defaultdict(list)
    for g in sorted(glob.glob(O + '/raw.*.tsv')):
        for l in open(g): n, z, a, *v, j = l.rstrip('\n').split('\t'); raw[int(n), z, a[1:]].append([float(q) for q in v])
    want = {(n, z) for n, x in X.items() for z in x['len']}; have = {k[:2] for k in raw}; short = [k for k, v in raw.items() if len(v) != 10]
    print('cells %d of %d, arm-cells without ten placements: %d' % (len(have), len(want), len(short)))
    if have != want or short: print('THE RUN IS NOT WHOLE: no verdict'); sys.exit(1)
    return [row(X[n], z, {a: [st.median(r[i] for r in raw[n, z, a]) for i in range(3)] for a in ARMS if (n, z, a) in raw}) for n, z in sorted(have)]
TW = {'b': ('tu', 'bc'), 'm': ('tu', 'mn')}
def med(v, f): return st.median(f(r) for r in v)
def ask(v, s):
    """class v: (word, cycles over the twin, part over the twin, noise in cycles, noise in parts)"""
    c = lambda r, a: r['cyc_' + a]; d = med(v, lambda r: c(r, s) - c(r, 't')) - med(v, lambda r: c(r, 'u') - c(r, 't')); q = med(v, lambda r: c(r, s) / c(r, 't')) - med(v, lambda r: c(r, 'u') / c(r, 't'))
    nd = max(med(v, lambda r: abs(c(r, x) - c(r, y))) for x, y in TW[s]); nq = max(med(v, lambda r: abs(c(r, x) / c(r, y) - 1)) for x, y in TW[s])
    return ('LOSS' if q > max(.02, nq) else 'loss under 2 %' if d > max(.5, nd) else 'holds'), d, q, nd, nq
def line(name, v, s, a=None):
    w, d, q, nd, nq = a or ask(v, s)
    return '  %-52s %5d cells  main %7.1f  new %7.1f  %+7.1f cycles %+6.1f %%  noise %4.1f, %4.1f %%  wrong %5.2f to %5.2f  instr %5.0f to %5.0f  %s' % (name[:52], len(v), med(v, lambda r: r['cyc_t']), med(v, lambda r: r['cyc_' + s]), d, 100 * q, nd, 100 * nq, med(v, lambda r: r['wrong_t']), med(v, lambda r: r['wrong_' + s]), med(v, lambda r: r['ins_t']), med(v, lambda r: r['ins_' + s]), w)
def is13(r):
    global _K13
    if _K13 is None: _K13 = {(q['flags'], q['pattern']) for q in A.load(H + '/../onewriter2_evidence/cells.tsv') if q['n'] in A.VM13}
    return (r['flags'], json.dumps(r['pattern'])) in _K13
def count(C, s, say):
    c = lambda r, a: r['cyc_' + a]; p = max(sorted(abs(c(r, x) / c(r, y) - 1) for r in C)[int(.95 * len(C))] for x, y in TW[s]); band = lambda r: max(3, p * c(r, 't'), *[abs(c(r, x) - c(r, y)) for x, y in TW[s]])
    w = [r for r in C if c(r, s) - c(r, 't') < -band(r)]; l = [r for r in C if c(r, s) - c(r, 't') > band(r)]; tot = sum(max(-200, min(200, c(r, s) - c(r, 't'))) for r in C); ok = len(w) >= 10 * len(l) and tot < 0
    say('  cells %d, 95th percentile of the twins %.1f %%; better %d, worse %d, summed %+.0f cycles: %s' % (len(C), 100 * p, len(w), len(l), tot, 'holds' if ok else 'TOO MANY WORSE CELLS')); return ok, l
def short13(v, s, name, say):
    d = med(v, lambda r: r['cyc_' + s] - r['cyc_t']) - med(v, lambda r: r['cyc_u'] - r['cyc_t']); w = 'holds' if d <= LIMIT13 else 'LOSS'; say('  %-52s %5d cells  %+.2f cycles over the twin, limit %.1f  %s' % (name, len(v), d, LIMIT13, w)); return w
def part(C, s, gate, say):
    """(the words of the classes, is the count of cells right, the worse cells)"""
    out = {}; ok, worse = count(C, s, say)
    if gate:
        v = [r for r in C if r['kind'] == 'L' and is13(r)]
        if v: out['the 13 on VM artifacts'] = short13(v, s, 'the 13 short failing calls on VM artifacts', say)
        names = {(r['flags'], r['pattern']) for r in v}; gone = sorted({(r['flags'], r['pattern']) for r in C if is13(r)} - names)
        say('    of the 13 patterns %d have the cell%s' % (len(names), '' if not gone else '; without one: %s' % gone))
        v = [r for r in C if r['kind'] == 'L' and r['ins_t'] <= 45 and r['engine'] == 'dfa']; G = [(k, q) for k, q in A.classes(C) if k != A.CLASS27] + ([('the DFA cells of kind=L short=1', v)] if v else [])
    else:
        v = [r for r in C if r['kind'] == 'L' and r['ins_t'] <= 45 and r['engine'] == 'vm']
        if v: out['short failing calls on VM artifacts'] = short13(v, s, 'short failing calls on VM artifacts', say)
        D = [r for r in C if r not in v]; G = [(k, [r for r in D if r['pop'] == k]) for k in dict.fromkeys(r['pop'] for r in D)] + [('texts ' + z, [r for r in D if r['kind'] == z]) for z in dict.fromkeys(r['kind'] for r in D)]
    for k, v in G: a = ask(v, s); out[k] = a[0]; say(line(k, v, s, a))
    return out, ok, worse
def verdict(C, say=print):
    corpus = [r for r in C if r['pop'] == 'corpus' or is13(r)]; rest = [r for r in C if r['pop'] != 'corpus']; R = {}; worse = {}
    for s, who in (('b', 'UNIT C'), ('m', 'UNIT C WITH THE MEND')):
        for g, L in (('GATE', corpus), ('KINDS', rest)):
            say('%s, %s' % (who, g)); o, ok, worse[s, g] = part(L, s, g == 'GATE', say); lost = [k for k, w in o.items() if w == 'LOSS']; small = [k for k, w in o.items() if w == 'loss under 2 %']
            R[s, g] = lost, small, ok; say('  -> %s: classes %d, LOSS %d, loss under 2 %% %d' % ('PASSES' if ok and not lost and not small else 'DOES NOT PASS', len(o), len(lost), len(small)))
    ps = lambda s: all(R[s, g][2] and not R[s, g][0] and not R[s, g][1] for g in ('GATE', 'KINDS')); no = lambda s: not any(R[s, g][0] for g in ('GATE', 'KINDS'))
    against = lambda s: '; '.join('%s: %s%s' % (g, ', '.join(R[s, g][0] + [k + ' (under 2 %)' for k in R[s, g][1]]) or 'no class', '' if R[s, g][2] else ', too many worse cells') for g in ('GATE', 'KINDS'))
    V = ('UNIT C STANDS' if ps('b') else 'UNIT C WITH THE MEND STANDS' if ps('m') else 'OPEN' if no('m') or no('b') else 'UNIT C STANDS BUT FOR KINDS' if not R['m', 'GATE'][0] else 'UNIT C FALLS')
    for s, who in (('b', 'unit C'), ('m', 'with the mend')): say('against %s: %s' % (who, against(s)))
    say('VERDICT: ' + V); return V, worse
def main(O, fn=None):
    C = load(O); COL = 'n flags pattern pop engine start stay ways states bynext kind moved'.split()
    if fn: open(fn, 'w').write('\t'.join(COL + [f + '_' + a for f in ('cyc', 'ins', 'wrong') for a in ARMS]) + '\n' + ''.join('\t'.join([json.dumps(r[c]) if c == 'pattern' else str(r[c]) for c in COL] + ['%.2f' % r[f + '_' + a] for f in ('cyc', 'ins', 'wrong') for a in ARMS]) + '\n' for r in C))
    V, worse = verdict(C); print('\nthe moved patterns, main / unit C / the mend, cycles a unit:')
    for r in C:
        if r['moved']: print('  %-2s %-28s %8.1f %8.1f %8.1f   wrong %6.2f %6.2f %6.2f   %s' % (r['kind'], r['pop'][:28], r['cyc_t'], r['cyc_b'], r['cyc_m'], r['wrong_t'], r['wrong_b'], r['wrong_m'], r['pattern'][:60]))
    for (s, g), l in worse.items():
        print('\nworse cells, %s, %s: %d' % ({'b': 'unit C', 'm': 'the mend'}[s], g, len(l)))
        for r in sorted(l, key=lambda r: r['cyc_t'] / r['cyc_' + s])[:40]: print('  %d:%-2s %-3s %8.1f to %8.1f cycles, wrong %.2f to %.2f, instructions %.0f to %.0f  %s' % (r['n'], r['kind'], r['engine'], r['cyc_t'], r['cyc_' + s], r['wrong_t'], r['wrong_' + s], r['ins_t'], r['ins_' + s], r['pattern'][:70]))
    print('\nVERDICT: ' + V)
def selftest(O):
    X = population(O); R = random.Random(1); bad = 0; words = lambda x: x['kind'].startswith('word lists'); base = {(n, z): R.uniform(30, 400) for n, x in X.items() for z in x['len']}
    def cells(fb, fm):
        C = []
        for (n, z), t in base.items():
            x = X[n]; g = lambda m: [t * m * (1 + R.gauss(0, .006)), t, 1.]; C.append(row(x, z, dict(t=g(1), u=g(1), b=g(fb(x, z)), c=g(fb(x, z)), m=g(fm(x, z)), n=g(fm(x, z)))))
        return C
    good = lambda x, z: .8; at = lambda f, m: lambda x, z: m if f(x, z) else .8; w = lambda x, z: words(x); cls = lambda x, z: x['kind'] == 'corpus' and x['stay'] > 9
    for name, fb, fm, want in (('a gain of 20 % everywhere', good, good, 'UNIT C STANDS'), ('unit C loses 20 % on the word lists, the mend 5 % better than main there', at(w, 1.2), at(w, .95), 'UNIT C WITH THE MEND STANDS'),
                               ('the mend loses 1.5 % on the word lists', at(w, 1.2), at(w, 1.015), 'OPEN'), ('both lose 10 % on the word lists', at(w, 1.1), at(w, 1.1), 'UNIT C STANDS BUT FOR KINDS'),
                               ('both lose 4 % where ten bytes or more stay, corpus', at(cls, 1.04), at(cls, 1.04), 'UNIT C FALLS'), ('the same text four times: no gain', lambda x, z: 1, lambda x, z: 1, 'OPEN')):
        v = verdict(cells(fb, fm), lambda l: None)[0]; bad += v != want; print('PLANT %s: %s%s' % (name, v, '' if v == want else '   WANTED ' + want))
    print('selftest', 'FAILS' if bad else 'holds'); return bad
if __name__ == '__main__': sys.exit(selftest(sys.argv[2]) if sys.argv[1] == 'selftest' else main(*sys.argv[2:]))
