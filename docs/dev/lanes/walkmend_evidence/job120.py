"""walkmend, job 120: the placed timing (../placed_evidence/placed.py) of main, unit C and the final text, with this lane's shapes beside 112's population.
   job120.py build MAIN UNITC FINAL OUT      OUT/src by ../freshtext_evidence/fresh.py (its texts, 32,768 a cell), then OUT/prog by placed.py; OUT fresh; 8 cores
   job120.py verdict OUT/prog [CELLS.tsv]    MEND_RULE.md's reading      job120.py selftest OUT/prog SCRATCH      made-up cycles through the same reader; SCRATCH fresh
pop115.json: number, kind, flags and pattern of job 115's 703, so that each keeps its number, and so its texts, whatever the corpus gained since.
Arms: Zt Zu main, Zb Zc unit C without the two rows, Zm Zn the final text where a row moves it. The new shapes come behind."""
import sys, os, re, json, random, subprocess, importlib.util
sys.dont_write_bytecode = True; os.environ['FRESH_N'] = '32768'
H = os.path.dirname(os.path.abspath(__file__)); L = H + '/..'; W8 = 'error|warning|fatal|panic|timeout|refused|denied|failed'
def module(name, fn):
    s = importlib.util.spec_from_file_location(name, fn); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
LISTS = [p % W8 for p in (r'^.*(%s)', r'(?m)^.*(?:%s)$', r'^.*(?:%s)$', r'\G.*?(%s)(\d+)?', r'^.*(?:%s)(?=\d|$)', r'^(?:.*(?:%s).*&~.*(?:abc|def|ghi|jkl|mno|pqr).*)$', r'^(?:.*(?:%s).*&.*[0-9].*)$')]
def shapes():
    """(kind, pattern): nl.py's three rounds and the lists that no population had"""
    for r in '123':
        os.environ['NL'] = r
        for kind, p in module('nl' + r, H + '/nl.py').P: yield 'new: newline, ' + (kind if kind in ('no way on', 'one way on', 'the newline behind') else 'one way on' if kind == 'one way on, r2' else 'two ways on or more' if kind == 'ways on, r2' else 'others'), p
    for p in LISTS: yield 'new: lists of words', p
def build(a, b, c, O):
    os.makedirs(O); sys.path[:0] = [L + '/freshtext_evidence']; import fresh; K = fresh.K; old = K.population
    def population():
        A = old(); at = {n: (kind, (f, p.encode('latin-1'))) for n, kind, f, p in json.load(open(H + '/pop115.json'))}; P = {}
        for n in range(max(at) + 1): kind, k = at.get(n, ('', ('', b'no walker %d' % n))); P[k] = (kind, A.pop(k)[1] if k in A else None)     # a number of 115 that had no walker stays one without
        assert list(P).index(at[max(at)][1]) == max(at)
        for kind, p in shapes(): P.setdefault(('', p.encode()), (kind, A.pop(('', p.encode()), (0, b'-' if '&' in p else None))[1]))
        for k, (_, j) in A.items(): P.setdefault(k, ('new: in the corpus since 115', j))
        return P
    K.population = population; r = fresh.build(a, b, c, O + '/src'); return r or subprocess.run([sys.executable, '-I', L + '/placed_evidence/placed.py', 'build', O + '/src', O + '/prog']).returncode
# the owner's accepted losses (../walkmend_rulings.md R-0): printed by themselves, in no class and in no count
def accepted(r):
    if r['pattern'] in (r'^(?:\w+ )+$', r'(?i:\G)*'): return 'accepted: ' + r['pattern']
    if r['kind'] == 'W' and r['pattern'].count('|') == 7 and 'refused' in r['pattern']: return 'accepted: the 8 words on long texts'
def short_vm(r): return r['kind'] == 'L' and r['ins_t'] <= 45 and r['engine'] == 'vm'
def read(O, fn=None, say=print):
    """what is left of the verdict: (the line, lost classes, [cells worse than main], [moved cells worse than unit C])"""
    A = module('placed_ana', L + '/placed_evidence/ana.py'); F = A.FA; C = A.load(O); N = [r for r in C if not accepted(r)]; d = lambda r, s, t: r['cyc_' + s] - r['cyc_' + t]
    say('\nTHE OWNER\'S ACCEPTED LOSSES (R-0), cycles a call, main / unit C / final; none of these cells is in anything below')
    for r in C:
        if accepted(r): say('  %-2s %8.1f %8.1f %8.1f  %s' % (r['kind'], r['cyc_t'], r['cyc_b'], r['cyc_m'], accepted(r) + ('' if r['kind'] != 'W' else '  ' + r['pattern'][:20])))
    v = [r for r in N if short_vm(r)]; say('  short failing calls on VM artifacts (accepted: about one cycle; the marks\' limit of 1.5 stands for them as a class): %d cells, median %+.2f, largest %+.1f' % (len(v), F.med(v, lambda r: d(r, 'm', 't')) if v else 0, max([d(r, 'm', 't') for r in v] or [0])))
    say('\nTHE MARKS OF JOB 115 ON ALL OTHER CELLS ("with the mend" is the final text)'); V, worse = F.verdict(N, say); lost = []
    for g, c in (('GATE', [r for r in N if r['pop'] == 'corpus' or F.is13(r)]), ('KINDS', [r for r in N if r['pop'] != 'corpus'])): o, ok, _ = F.part(c, 'm', g == 'GATE', lambda s: None); lost += [k for k, w in o.items() if w != 'holds'] + [g + ': too many worse cells'] * (not ok)
    band = lambda r, s, t: max(3, .02 * r['cyc_' + t], abs(d(r, 't', 'u')), abs(d(r, 'b', 'c')), abs(d(r, 'm', 'n')))
    a = sorted((r for r in N if d(r, 'm', 't') > band(r, 'm', 't')), key=lambda r: -d(r, 'm', 't') / r['cyc_t']); b = sorted((r for r in N if r['moved'] and d(r, 'm', 'b') > band(r, 'm', 'b')), key=lambda r: -d(r, 'm', 'b') / r['cyc_b'])
    for name, l, t in (('DEARER THAN MAIN, every cell by name', a, 't'), ('DEARER THAN UNIT C, every cell that a row moved', b, 'b')):
        say('\n%s (over 3 cycles, 2 %% and the twins): %d' % (name, len(l)))
        for r in l: say('  %-2s %-3s %-34s main %8.1f unit C %8.1f final %8.1f  wrong %.2f %.2f %.2f  %s%s' % (r['kind'], r['engine'], r['pop'][:34], r['cyc_t'], r['cyc_b'], r['cyc_m'], r['wrong_t'], r['wrong_b'], r['wrong_m'], '' if r['moved'] else '(no row moved it) ', r['pattern'][:80]))
    say('\nEVERY CELL THAT A ROW MOVED, main / unit C / final')
    for r in C:
        if r['moved']: say('  %-2s %-3s %-34s %8.1f %8.1f %8.1f  %s' % (r['kind'], r['engine'], r['pop'][:34], r['cyc_t'], r['cyc_b'], r['cyc_m'], r['pattern'][:90]))
    if fn: F.load = lambda O: C; F.main(O, fn); A.tables(C, say)
    say('\n115\'s own line, which asks unit C first: ' + V + '\nVERDICT OF THE FINAL TEXT, accepted losses aside: ' + ('DOES NOT HOLD: ' + '; '.join(lost) if lost else 'HOLDS IN EVERY CLASS') + '; cells dearer than main %d, moved cells dearer than unit C %d, named above' % (len(a), len(b))); return V, lost, a, b
def selftest(O, D):
    P = {x['n']: x for x in json.load(open(O + '/pop.json')) if 'bad' not in x}; R = random.Random(3); bad = 0; base = {(n, z): R.uniform(60, 400) for n, x in P.items() for z in x['len']}
    new = lambda x: x['kind'] == 'new: newline, no way on'; acc = lambda x, z: accepted(dict(pattern=x['k'][1], kind=z))
    for name, where, want in (('only accepted cells lose', lambda x, z, p: bool(acc(x, z)), (False, 0, 0)), ('the final text loses on one new kind', lambda x, z, p: new(x) and x['moved'] and p in ('Zm', 'Zn'), (True, 1, 1)), ('nothing loses', lambda x, z, p: False, (False, 0, 0))):
        d = D + '/' + name.replace(' ', '_'); os.makedirs(d); json.dump(list(P.values()), open(d + '/pop.json', 'w')); open(d + '/offsets.tsv', 'w').write(open(O + '/offsets.tsv').read())
        with open(d + '/raw.0.tsv', 'w') as w:
            for (n, z), t in base.items():
                for p in P[n]['bytes']:
                    for j in range(12): w.write('%d\t%s\t%s\t%.2f\t%.2f\t1.000\t1.00\t%d\n' % (n, z, p, t * (1 if p in ('Zt', 'Zu') else 1.3 if where(P[n], z, p) else .8) * (1 + R.gauss(0, .004)), t, j))
        V, lost, a, b = read(d, None, lambda s: None); got = (any(k.startswith('new: newline, no way') for k in lost), min(1, len(a)), min(1, len(b))); ok = got == want and (want[0] or not lost); bad += not ok; print('PLANT %s: %s, classes lost %s, cells dearer than main %d, than unit C %d%s' % (name, V, lost, len(a), len(b), '' if ok else '   NOT AS WANTED'))
    print('selftest', 'FAILS' if bad else 'holds'); return bool(bad)
if __name__ == '__main__':
    c, *a = sys.argv[1:]; sys.exit(build(*a) if c == 'build' else selftest(*a) if c == 'selftest' else bool(read(*a) and 0))
