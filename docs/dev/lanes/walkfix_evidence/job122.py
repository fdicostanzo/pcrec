"""walkfix, job 122: words of bytes the rates call rare, the start value of `last`, and a list of 500 words, timed as job 121 was (the same reader, the same placed programs), 32,768 fresh texts a cell.
   job122.py build MAIN BEFORE WITHOUT WITH OUT    the four hold pcrec; OUT fresh; WORKERS (2)      job122.py verdict OUT [CELLS.tsv]   RARE_RULE.md's reading      job122.py selftest OUT SCRATCH
Arms, in job 121's letters: t main, b before the new start value (112446e6a), m with it and without R-1a (0c2681341), f with R-1a (baa52f87d).
Texts beside job 121's: N, 8 to 60 characters in the words' own letters, and X, 2,600 of them: whole words, cut ones, words with a wrong letter, loose letters. Job 121's are ordinary
prose and walks by the default rates, where these bytes are rare."""
import sys, os, re, json, random, collections, subprocess, time
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import job121 as J, most
fresh, placed, K, A_ = J.fresh, J.placed, J.K, J.A_
big = lambda a: most.words('any first letter')[:500]
SETS = {'capitals': 'ERROR WARNING FATAL PANIC TIMEOUT REFUSED DENIED ABORT'.split(), 'methods': 'GET POST PUT DELETE HEAD PATCH TRACE OPTIONS'.split(), 'numbers': '1204 3391 5520 7782 9043 2267 4410 8125'.split(),
        'Russian': 'ошибка сбой паника тревога запрет авария утечка разрыв'.split(), 'three capitals': 'ERROR WARNING FATAL'.split(), '500 words': big(0)}
FORMS = {'^.*(..)': '^.*(?:%s)', '(?m)^.*(..)': '(?m)^.*(?:%s)', '^[^,]*(..)$': '^[^,]*(?:%s)$'}
J.WORDS = SETS; J.ROWS = [(s, len(w), f, p % '|'.join(w)) for s, w in SETS.items() for f, p in FORMS.items() if s != '500 words' or f == '^.*(..)']
J.AT = {p.encode(): (f, (s, n)) for s, n, f, p in J.ROWS}
ORDINARY, OWN = ('M', 'L', 'E', 'PM', 'PF', 'W', 'T'), ('N', 'X')
def own(ws, n, lo, hi, R):
    """n texts of the words' own letters"""
    al = ''.join(ws); out = []
    for _ in range(n):
        size = R.randint(lo, hi); s = ''
        while len(s) < size:
            w = R.choice(ws); z = R.random()
            s += w if z < .08 else w[:R.randint(1, len(w) - 1)] if z < .45 else w[:(j := R.randrange(len(w)))] + R.choice(al) + w[j + 1:] if z < .6 else ''.join(R.choice(al) for _ in range(R.randint(1, 7)))
            s += R.choice((' ', ' ', ' ', '-', ': ', ''))
        out.append(s[:size].encode())
    return out
OLD = fresh.texts
def texts(d, k, m, R):
    out, few, fam = OLD(d, k, m, R); ws = SETS[fam[1][0]]; out['N'] = own(ws, fresh.N, 8, 60, R); out['X'] = own(ws, 256, 2600, 2600, R); return out, few, fam
fresh.texts = texts
def long_list(a):
    """the 500 words: main has no walker there, so no walks by its machine; the kinds PM PF W N X"""
    n, dirs, O = a; s, size, form, p = J.ROWS[n]; d = '%s/src/%d' % (O, n); k = ('', p.encode()); ws = SETS[s]; R = random.Random(n)
    try:
        import wc
        os.makedirs(d); T = {'Zt': K.emit(dirs[0] + '/pcrec', k, 'Zt'), 'Zu': K.emit(dirs[0] + '/pcrec', k, 'Zu'), 'Zb': K.emit(dirs[1] + '/pcrec', k, 'Zb'), 'Zc': K.emit(dirs[1] + '/pcrec', k, 'Zc')}
        assert [A_.st(T[z], z, 'ENGINE') for z in ('Zt', 'Zb')] == ['vm', 'dfa'] and all(K.emit(x + '/pcrec', k, 'Zb') == T['Zb'] for x in dirs[2:]), 'not main\'s VM against one DFA text'
        x = dict(n=n, k=['', p], kind='lists', engine='vm', moved=False, states=0, stay=0, ways=0, classes=0, start='zero', bynext=0, surprise=0, few={}, len={}, different={}, walks={}, texts={}, asked=[0, 0], table=[T['Zb'].count('static const void *const to['), 0],
                 set=s, size=size, form=form, firsts=len({w[0] for w in ws}), same={'m': 'b', 'f': 'b'}, obj={}, bytes={})
        for z, t in T.items():
            open('%s/%s.c' % (d, z), 'w', encoding='latin-1').write(t); A_.must('timeout', '300', 'gcc', '-O2', '-w', '-c', '%s/%s.c' % (d, z), '-o', '%s/%s.o' % (d, z))
            x['bytes'][z] = len(t); x['obj'][z] = sum(int(q) for q in A_.must('size', '%s/%s.o' % (d, z)).split('\n')[1].split()[:2])
        open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % z for z in T)); A_.must('gcc', '-O2', '-w', '-I' + d, H + '/../freshtext_evidence/fresh.c', *['%s/%s.o' % (d, z) for z in T], '-o', d + '/x0', '-z', 'noexecstack')
        M = re.compile(p.encode()); C = collections.defaultdict(list)
        for t in dict.fromkeys(q.encode() for q in wc.pieces(False, 3 * fresh.N, 31, 7)): C['PM' if M.match(t) else 'PF'].append(t)
        C['W'] = [(q[:-5] + R.choice(ws)[:9]).encode() for q in wc.pieces(False, 256, 2600, 2)]; C['N'] = own(ws, fresh.N, 8, 60, R); C['X'] = own(ws, 256, 2600, 2600, R)
        for z, L in C.items():
            L = L[:fresh.N]; A_.wr(d + '/ask', L[:256]); t0 = time.time(); A_.must(d + '/x0', 'res', d + '/ask'); L = L[:max(64, int(.1 / max(1e-9, (time.time() - t0 - .002) / 256)))]
            A_.wr('%s/%s' % (d, z), L); x['len'][z] = round(sum(map(len, L)) / len(L), 1); x['texts'][z] = len(L); x['different'][z] = len(set(L)); x['walks'][z] = 0
            r = [int(q) for q in A_.must(d + '/x0', 'check', '%s/%s' % (d, z), '3').split()]; x['asked'] = [x['asked'][0] + r[0], x['asked'][1] + r[1]]
        return placed.one((x, O + '/src', O + '/prog'))
    except Exception as e: return dict(n=n, k=['', p], bad='%s %s' % (type(e).__name__, str(e)[:400]))
def one(a): return long_list(a) if J.ROWS[a[0]][0] == '500 words' else J.one(a)
def build(*a):
    *dirs, O = a; os.makedirs(O + '/src'); os.makedirs(O + '/prog')
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', 2))) as P: X = list(P.map(one, [(n, dirs, O) for n in range(len(J.ROWS))], chunksize=1))
    json.dump(X, open(O + '/prog/pop.json', 'w')); bad = [x for x in X if 'bad' in x]; ok = [x for x in X if 'bad' not in x]
    print('patterns %d, bad %d; cells %d; calls an arm compared with main %d, matches %d, again in the placed programs %d' % (len(X), len(bad), sum(len(x['len']) for x in ok), *[sum(x['asked'][i] for x in ok) for i in (0, 1)], sum(x['again'][0] for x in ok)))
    for x in ok: print('  %-15s %-14s own texts of arms %s; object bytes %s; cells %s' % (x['set'], x['form'], x['same'], x['obj'], x['len']))
    for x in bad: print('BAD', x['n'], x['k'][1][:60], x['bad'])
    return bool(bad)
def word(w): return 'for' if 'CHEAPER' in w and 'DEARER' not in w else 'against' if 'DEARER' in w and 'CHEAPER' not in w else 'even' if set(w) == {'even'} else 'mixed'
def read(O, fn=None, say=print):
    """(the word for R-1a, its sets, the word for the start value, the word for 500 words)"""
    C = J.load(O)
    for r in C: r['set'] = J.ROWS[r['n']][0]; r['text'] = 'own' if r['z'] in OWN else 'ordinary'; r['length'] = 'long' if r['z'] in 'XW' else 'short'
    L = [r for r in C if not r['learnt']]; V = [r for r in L if r['set'] != '500 words']; B = [r for r in L if r['set'] == '500 words']; W = [r for r in V if r['set'] != 'three capitals']; out = {}
    def classes(v, a, b, *fs):
        for f in fs:
            say(' by ' + ', '.join(f)); G = J.by(v, *f)
            for k, c in G.items(): say(J.line(' '.join(map(str, k)), c, a, b))
        return G
    say('\nR-1a: with it against without, %d cells' % len(V)); classes(V, 'f', 'm', ('set',), ('text',), ('set', 'z'), ('form',)); G = classes(V, 'f', 'm', ('set', 'text'))
    sets = {s: word([J.ask(c, 'f', 'm')[0] for k, c in G.items() if k[0] == s]) for s in SETS if s != '500 words'}; u = {sets[s] for s in sets if s != 'three capitals'}
    r1 = 'R-1A STANDS' if u <= {'for', 'even'} else 'R-1A FALLS' if u <= {'against', 'even'} else 'OPEN'
    say('\nagainst main: with R-1a, then without')
    for a in 'fm': classes(V, a, 't', ('set', 'text'), ('set', 'z'))
    say('\nthe start value `subject_length + 1` against -1, the same text otherwise, %d cells' % len(W)); classes(W, 'm', 'b', ('set',), ('z',)); G = classes(W, 'm', 'b', ('length',)); w = [J.ask(c, 'm', 'b')[0] for c in (*G.values(), W)]
    r2 = 'THE START VALUE COSTS' if 'DEARER' in w else 'THE START VALUE IS FREE'
    say('\n500 words: the DFA by tables against main\'s VM'); G = classes(B, 'm', 't', ('z',)); w = [J.ask(c, 'm', 't')[0] for c in G.values()]; r3 = {'for': '500: THE DFA', 'against': '500: THE VM', 'even': '500: EVEN', 'mixed': '500: BY TEXT'}[word(w)]
    if fn: open(fn, 'w').write('n\tset\tform\ttext\t' + '\t'.join('%s_%s' % (q, a) for q in ('cyc', 'ins', 'wrong') for a in 'tbmf') + '\n' + ''.join('%d\t%s\t%s\t%s\t%s\n' % (r['n'], r['set'], r['form'], r['z'], '\t'.join('%.2f' % r[a][i] for i in range(3) for a in 'tbmf')) for r in C))
    say('\nVERDICT: %s %s; %s; %s' % (r1, sets, r2, r3)); return r1, r2, r3
def selftest(O, D):
    P = {x['n']: x for x in placed.good(json.load(open(O + '/pop.json')))}; R = random.Random(5); bad = 0; base = {(n, z): R.uniform(60, 400) for n, x in P.items() for z in x['len']}; lst = ('Zf', 'Zg'); big_ = lambda x: x['set'] == '500 words'
    for name, cost, want in (('R-1a costs 8 percent on ordinary text', lambda x, p, z: 1.08 if p in lst and z in ORDINARY else 1, ('R-1A FALLS', 'THE START VALUE IS FREE', '500: EVEN')),
                             ('R-1a gains 8 percent on its own text', lambda x, p, z: .92 if p in lst and z in OWN else 1, ('R-1A STANDS', 'THE START VALUE IS FREE', '500: EVEN')),
                             ('R-1a loses on the one and gains on the other', lambda x, p, z: 1 if p not in lst else .92 if z in OWN else 1.08, ('OPEN', 'THE START VALUE IS FREE', '500: EVEN')),
                             ('the start value costs 6 percent, the VM is twice as dear', lambda x, p, z: (2 if p in ('Zt', 'Zu') else 1) if big_(x) else 1 if p in ('Zt', 'Zu', 'Zb', 'Zc') else 1.06, ('R-1A STANDS', 'THE START VALUE COSTS', '500: THE DFA')),
                             ('the VM is cheaper', lambda x, p, z: .5 if big_(x) and p in ('Zt', 'Zu') else 1, ('R-1A STANDS', 'THE START VALUE IS FREE', '500: THE VM'))):
        d = D + '/' + name.replace(' ', '_').replace(',', ''); os.makedirs(d); json.dump(list(P.values()), open(d + '/pop.json', 'w')); open(d + '/offsets.tsv', 'w').write(open(O + '/offsets.tsv').read())
        with open(d + '/raw.0.tsv', 'w') as w:
            for (n, z), t in base.items():
                for p in P[n]['bytes']:
                    for j in range(placed.LAY): w.write('%d\t%s\t%s\t%.2f\t%.2f\t1.000\t1.00\t%d\n' % (n, z, p, t * cost(P[n], p, z) * (1 + R.gauss(0, .004)), t, j))
        g = read(d, None, lambda s: None); ok = g == want; bad += not ok; print('PLANT %s: %s%s' % (name, g, '' if ok else '   WANTED %s' % (want,)))
    print('selftest', 'FAILS' if bad else 'holds'); return bool(bad)
if __name__ == '__main__':
    c, *a = sys.argv[1:]; sys.exit(build(*a) if c == 'build' else selftest(*a) if c == 'selftest' else bool(read(*a) and 0))
