"""walkfin, job 143: what a walk of many choices costs and gains by jumping by tables (PCREC_WALK_MAX_SWITCHES, _TESTS), what it would with its home state as a `switch`, and the DFAs that came in or back.
   large.py build OUT MAIN BEFORE NOW   one folder of programs a pattern (../losscause_evidence/lab.py), OUT fresh; MAIN 786e8782c, BEFORE 626e5ea31, NOW this lane's: paths of `pcrec`
   large.py count OUT CORE              instructions and wrong guesses a call, no cycles (not a timing)          large.py time OUT CORE [TSV]   cycles, and LARGE_RULE.md's reading: only in a queued job
   large.py selftest OUT                made-up cycles through the same reader
Arms: main and now twice (the twins are the noise), before, and now with ONE change: its home, the state most tables lead to, ends in a `switch`. Every arm gives main's answer on every text from 0 and 1."""
import sys, os, re, json, random, collections, statistics as st
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../losscause_evidence', H + '/../wordcause_evidence', H + '/../walkfix_evidence']
import lab
from lab import must, program, run
N, LONG, NL = 8192, 2600, 2048
def words(n, al, lo=4, hi=9, seed=143):
    r = random.Random('%s %d' % (al[:3], seed)); w = {}
    while len(w) < n: w[''.join(r.choice(al) for _ in range(r.randint(lo, hi)))] = 1
    return list(w)
CAP, LOW, DIG = 'ABCDEFGHIKLMNOPRSTUVWXYZ', 'abcdefghiklmnoprstuvwxyz', '0123456789'
THREE = r'(?:(?:a|b)*a(?:a|b){10}c|d(?:a|b)*a(?:a|b){8}c|e(?:a|b)*a(?:a|b){7}c|f(?:a|b)*a(?:a|b){5}c)'
LIT = ''.join(random.Random(300).choices('abcdefgh', k=300))
def lists():
    """{name: (pattern, options, its words or None, a maker of one piece of its own text or None)}"""
    d = lambda R: ''.join(R.choice(DIG) for _ in range(R.choice((1, 2, 3, 5, 9, 20, 40)))) + R.choice(';,;,;,;,x'); ab = lambda R: ''.join(R.choice('ab') for _ in range(R.randint(5, 30))) + R.choice('ccab')
    line = lambda R: ''.join(R.choice('abc defgh xx ') for _ in range(R.choice((3, 8, 20, 35)))) + '\n'; L = {}
    for n in (12, 20, 40, 90, 130): w = words(n, CAP); L['%d capitals' % n] = ('^.*(?:%s)' % '|'.join(w), [], w, None)
    w = words(40, CAP, seed=7); L['40 capitals, (?m) $'] = ('(?m)^.*(?:%s)$' % '|'.join(w), [], w, None); w = words(40, DIG); L['40 numbers'] = ('^.*(?:%s)' % '|'.join(w), [], w, None)
    w = words(488, LOW); L['488 words'] = ('^.*(?:%s)' % '|'.join(w), [], w, None)
    for n in (60, 200): L['digits to %d' % n] = (r'^(?:\d{1,%d}[;,])*' % n, [], None, d)
    L['a line to 400'] = (r'^(?:.{1,400}\n)*', [], None, line); L['512 states of a, b'] = ('^(?:a|b)*a(?:a|b){8}c', [], None, ab); L['r458 F1'] = ('^' + THREE, [], None, ab)
    L['a literal of 300'] = ('^(?s:.)*' + LIT, [], None, lambda R: LIT[:R.choice((2, 5, 20, 299, 300))]); L['r458 F5'] = (r'^(?:x{2,15}\n|[^\n]{1,40}\b)*', [], None, line)
    L['letter, digit'] = (r'(*UCP)^(?:\p{L}\d;)*', ['-e', 'utf8'], None, lambda R: R.choice('abzéжß') + R.choice(DIG) + R.choice(';;;;;;;,'))
    L['words under utf8'] = (r'(*UCP)^(?:\p{L}+[ ,])*', ['-e', 'utf8'], None, lambda R: R.choice(('the', 'request', 'of', 'message', 'user', 'запрос', 'и', 'ошибка', 'сервер', 'на')) + R.choice('       ,.'))
    return L
def texts(n, p, w, make):
    """P prose and F prose no match is in, 31 bytes; W prose of 2,600 that ends in a word; N own text of 8 to 60; X own text of 2,600"""
    R = random.Random('large ' + n); out = {}
    if w:
        import wc, job122
        q = wc.pieces(False, N, 31, 143); long = wc.pieces(False, NL, LONG, 9); out['F'] = [x.encode() for x in q]; out['P'] = [(x[:R.randint(0, 20)] + R.choice(w) + x[:4]).encode() for x in q]
        out['W'] = [(x[:-9] + R.choice(w)).encode() for x in long]; out['N'] = job122.own(w, N, 8, 60, R); out['X'] = job122.own(w, NL, LONG, LONG, R); return out
    def one(size):
        s = ''
        while len(s) < size: s += make(R)
        return s[:size].encode()
    return {'N': [one(R.randint(8, 60)) for _ in range(N)], 'X': [one(LONG) for _ in range(NL)]}
TABLE = re.compile(r'    \{\n        static const void \*const to\[\d+\] = \{ ([^}]*) \};\n        goto \*to\[(\w+\[subject\[at\+\+\]\])\];\n    \}\n')
def home(c):
    """the walk with its home's jump by the table as a `switch`"""
    to = collections.Counter(l[2:].split('_w')[0] for m in TABLE.finditer(c) for l in set(m[1].split(', '))); own = {}     # the table in each state's own text
    for l in to:
        i = c.find('\n%s:' % l); m = i >= 0 and TABLE.search(c, i)
        if m and not re.search(r'\ns\d+:', c[i + 2:m.start()]): own[l] = m
    h = next(l for l, _ in to.most_common() if l in own); m = own[h]
    L = m[1].split(', '); most = collections.Counter(L).most_common(1)[0][0]; g = collections.OrderedDict()
    for k, l in enumerate(L): g.setdefault(l, []).append(k)
    return c[:m.start()] + '    switch (%s) {\n' % m[2] + ''.join('    %s: goto %s;\n' % (' '.join('case %d:' % k for k in ks).rstrip(':'), l[2:]) for l, ks in g.items() if l != most) + '    default: goto %s;\n    }\n' % most[2:] + c[m.end():]
WHAT = {'ta': 'main', 'tb': 'main, twin', 'ba': 'before (switches, tests)', 'na': 'now (tables)', 'nb': 'now, twin', 'ha': 'now, the home a switch'}
def build(O, *exe):
    os.makedirs(O); lab.SC = O; J = {}; own = {'Zt': 'Zt', 'Zb': 'Zb', 'Zn': 'Zn', 'Zh': 'Zn'}     # the prefix in an arm's text
    def emit(x, a, p, o):
        import subprocess
        r = subprocess.run([x, '-p', a, '--features', 'all', *o, '-o', '-', '--pattern', p], capture_output=True); assert r.returncode == 0, r.stderr[-300:]; return r.stdout.decode('latin-1').replace('#include "-.h"', '')
    def asm(c, a, t): f = '%s/%s.%s' % (O, t, a); open(f + '.c', 'w', encoding='latin-1').write(c); must('gcc', '-O2', '-w', '-S', f + '.c', '-o', f + '.s'); return open(f + '.s', encoding='latin-1').read(), own[a]
    for i, (n, (p, o, w, make)) in enumerate(lists().items()):
        C = {a: emit(x, a, p, o) for a, x in zip(('Zt', 'Zb', 'Zn'), exe)}; C['Zh'] = home(C['Zn']); S = {a: asm(c, a, 'q%d' % i) for a, c in C.items()}
        says = {a: '%s, %d tables, %d switches, %d bytes' % (re.search(r'RX_ENGINE "(\w+)"'.replace('RX', own[a].upper()), C[a])[1], len(re.findall(r'goto \*to\[', C[a])), len(re.findall(r'    switch \(%s__walk' % own[a], C[a])), len(C[a])) for a in C}
        d, off = program('q%d' % i, {'ta': S['Zt'], 'tb': S['Zt'], 'ba': S['Zb'], 'na': S['Zn'], 'nb': S['Zn'], 'ha': S['Zh']}); x = '%s/texts.%d' % (O, i); os.makedirs(x); T = texts(n, p, w, make)
        for z, l in T.items(): open('%s/%s' % (x, z), 'wb').write(b''.join(len(q).to_bytes(4, 'little') + q for q in l))
        J[n] = (d, off, list(T), x, bool(w), p[:60]); print('PATTERN', n, p[:60], o, says, flush=True)
        for z in T: print('   %s %d texts, %d different; calls, matches: %s' % (z, len(T[z]), len(set(T[z])), must(d + '/x0', 'check', x + '/' + z, '2').strip()), flush=True)
    json.dump(J, open(O + '/q.json', 'w'))
def mark(D, z, a, b):
    """the word for arm a against arm b in cell z, with the difference and the noise"""
    c = {k: st.median(v[0] for v in D[z, k]) for k in WHAT}; d = c[a] - c[b]; noise = max(abs(c['ta'] - c['tb']), abs(c['na'] - c['nb'])); sure = abs(d) > max(noise, .02 * c[b], .5)
    return ('even' if not sure else 'DEARER' if d > 0 else 'CHEAPER'), d, noise, 100 * d / c[b]
def read(J, R, say=print):
    """LARGE_RULE.md's reading of {pattern: {(text, arm): ..}}"""
    M = {(n, z, q): mark(R[n], z, *q) for n in R for z in J[n][2] for q in (('na', 'ba'), ('na', 'ta'), ('ha', 'na'))}
    for n in R:
        say('PATTERN %s: %s' % (n, J[n][5])); lab.show(R[n], J[n][2], WHAT) if say is print else None
        for z in J[n][2]: say('   %-2s ' % z + '; '.join('%s %s %+.1f cycles %+.1f %% (noise %.1f)' % (t, *(lambda m: (m[0], m[1], m[3], m[2]))(M[n, z, q])) for t, q in (('now/before', ('na', 'ba')), ('now/main', ('na', 'ta')), ('home/now', ('ha', 'na')))))
    L = [(n, z) for n in R if J[n][4] for z in J[n][2]]; w = collections.Counter(M[n, z, ('ha', 'na')][0] for n, z in L); allw = collections.Counter(M[n, z, ('ha', 'na')][0] for n in R for z in J[n][2])
    v1 = 'THE HOME AS A SWITCH' if w['CHEAPER'] * 2 > len(L) and not allw['DEARER'] else 'TABLES THROUGHOUT'
    new = {n: [M[n, z, ('na', 'ba')][0] for z in J[n][2] if z in 'WX'] for n in ('488 words', 'r458 F1', 'r458 F5') if n in R}
    v2 = '; '.join('%s: %s' % (n, 'THE DFA' if set(x) == {'CHEAPER'} else 'THE VM' if set(x) == {'DEARER'} else 'BY TEXT') for n, x in new.items())
    v3 = [(n, z) for n in R for z in J[n][2] if M[n, z, ('na', 'ta')][0] == 'DEARER']
    say('\nhome as a switch against tables throughout: lists %s, all %s' % (dict(w), dict(allw))); say('dearer than main: %s' % (', '.join('%s %s' % x for x in v3) or 'nowhere')); say('dearer than before: %s' % (', '.join('%s %s' % (n, z) for n in R for z in J[n][2] if M[n, z, ('na', 'ba')][0] == 'DEARER') or 'nowhere'))
    say('VERDICT: %s; %s' % (v1, v2)); return v1, v2, v3
def selftest(O):
    J = json.load(open(O + '/q.json')); R = random.Random(1); bad = 0
    for name, cost, want in (('nothing differs', lambda n, a: 1, ('TABLES THROUGHOUT', 'BY TEXT', 0)), ('the home gains 6 percent in lists', lambda n, a: .94 if a == 'ha' and J[n][4] else 1, ('THE HOME AS A SWITCH', 'BY TEXT', 0)),
                             ('.. and costs 6 elsewhere', lambda n, a: (.94 if J[n][4] else 1.06) if a == 'ha' else 1, ('TABLES THROUGHOUT', 'BY TEXT', 0)), ('before is twice as dear', lambda n, a: 2 if a == 'ba' else 1, ('TABLES THROUGHOUT', 'THE DFA', 0)),
                             ('before is half as dear, main 10 percent less', lambda n, a: .5 if a == 'ba' else .9 if a[0] == 't' else 1, ('TABLES THROUGHOUT', 'THE VM', 1))):
        D = {n: {(z, a): [(1000 * cost(n, a) * (1 + R.gauss(0, .002)), 0, 0, 0) for _ in range(8)] for z in J[n][2] for a in WHAT} for n in J}; g = read(J, D, lambda s: None); ok = g[0] == want[0] and all(x.endswith(want[1]) for x in g[1].split('; ')) and bool(g[2]) == bool(want[2]); bad += not ok; print('PLANT %s: %s%s' % (name, g[:2], '' if ok else '  WANTED %s' % (want,)))
    print('selftest', 'FAILS' if bad else 'holds'); return bad
if __name__ == '__main__':
    c, O, *a = sys.argv[1:]
    if c == 'build': build(O, *a)
    elif c == 'selftest': sys.exit(selftest(O))
    else:
        J = json.load(open(O + '/q.json')); R = {}
        for n, (d, off, Z, x, w, p) in J.items():
            R[n] = run(d, off, n, Z, a[0], rounds=8 if c == 'time' else 2, check=False, texts=x); print('read', n, 'load', os.getloadavg()[0], flush=True)
            if c == 'count':
                for z in Z: print('   %-2s' % z, '; '.join('%s %.0f instr, %.2f wrong' % (WHAT[k], st.median(v[1] for v in R[n][z, k]), st.median(v[2] for v in R[n][z, k])) for k in ('ta', 'ba', 'na', 'ha')), flush=True)
        if c == 'time':
            read(J, R)
            if a[1:]: open(a[1], 'w').write('pattern\ttext\tarm\tplacement\tcycles\tinstructions\twrong\toffset\n' + ''.join('%s\t%s\t%s\t%d\t%.2f\t%.2f\t%.3f\t%d\n' % (n, z, k, j, *v) for n in R for (z, k), V in R[n].items() for j, v in enumerate(V)))
        print('LARGE COMPLETE')
