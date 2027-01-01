"""walkmend: when does the row `loop-back` pay?   nl.py build MAIN UNITC LOOPS STEP OUT (OUT fresh; each holds pcrec)      nl.py time OUT CORE [LAYS]      nl.py read OUT
Job 115's method (../losscause_evidence/lab.py, ../freshtext_evidence/fresh.py): fresh texts from main's machine and this tree's prose, every arm at 0, 16, 32, 48 equally often, twins.
Arms: ca cb unit C twice, lo the row everywhere (a loop behind it), st the row everywhere (one step behind it), sb st again."""
import sys, os, json, random, collections, statistics as st, re
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; os.environ.setdefault('FRESH_N', '32768'); sys.path[:0] = [H + '/../losscause_evidence', H + '/../freshtext_evidence']
import fresh, lab, arms as A, kinds as K
RATE = [0] * 256
for l in open(H + '/../../../../src/findings/default.rxt'):
    m = re.match(r'\s*row ([0-9a-f]{2}) (\d+)', l)
    if m: RATE[int(m[1], 16)] = int(m[2])
# a class and its newline's share of the two, by the default rates, is what varies: 0.01 to 0.35
SETS = [r'[^,\n]', r'[^ \n]', r'[a-z]', r'[a-z0-9]', r'[a-m]', r'[n-z]', r'[a-f]', r'[ a]', r'[i-l0-9]', r'[ \t]', r' ', r'[0-9a]', r'[st]', r'[0-9]', r'e', r'[bdf]', r'a', r'[A-J]', r't', r'[w-z]', r'l', r'[.,;]', r'c']
P = []
for s in SETS: i = '[%s\\n]' % s.strip('[]') if s[:2] != '[^' else s.replace('\\n', ''); P.append(('no way on', '^%s*$' % i))
for s in (r'[a-z]', r'[a-f]', r' ', r'[0-9]', r'e', r't', r'c'): i = '[%s\\n]' % s.strip('[]'); P.append(('the newline behind', '^%s*$\\n' % i))
# one way on, taken more or less often: `;` is 0.0003 of the default rates, `=` 0.003, a digit 0.07, a small letter 0.7
for i, o in ((r'[ \n]', ';'), (r'[ \n]', '='), (r'[ \n]', r'\d'), (r'[ \n]', '[a-z]'), (r'[a-f\n]', ';'), (r'[a-f\n]', ' '), (r'[0-9\n]', ';'), (r'[0-9\n]', ','), (r'[0-9\n]', ' '), (r'[e\n]', ';'), (r'[e\n]', 't'), (r'[^,]', ','), (r'[a-z\n]', ','), (r'[a-z\n]', ' ')): P.append(('one way on', '^(?:%s+(?:$|%s))*$' % (i, o)))
P += [('A&B', r'^(?:[ \n]*&.{4,}$)'), ('A&B', r'^(?:[0-9\n]*$&(?s:.)*7(?s:.)*)'), ('A&~B', r'^(?:[ \n]*$&~ )'), ('A&~B', r'^(?:[a-f\n]*$&~(?s:.)*aa(?s:.)*)'), (r'\G', r'\G[ \n]*$'), (r'\G', r'\G[a-z\n]*$\n'), (r'\G', r'\G[^,]*$'), ('the known', r'^\s*$\n'), ('the known', r'^\s*$'), ('the known', r'^(?:\w+\b\W*)+$'), ('the known', r'(?s)^x(?:.)*$'), ('the known', r'^[^x]*(?:$x)?')]
# round 2 (NL=2): the newline's weight against the weight of the ways on, 0.07 to 0.3, where round 1 turned round between 0.080 and 0.133; the last six have two to four ways on
if os.environ.get('NL') == '2':
    P = [('one way on, r2', '^(?:[%s\\n]+(?:$|%s))*$' % (i, o)) for i, os_ in (('0-9', (' ', '[on]', 'e', '[lkdx]', '[ru]', 'n', 'h')), (' ', ('[0-9a-c]', '[on]', 'e', '[ru]', 'n', 'h')), ('A-J', (' ', '[on]', 'e', '[ru]', 'n', 'h')), ('e', ('[on]', '[ru]', 'n'))) for o in os_]
    P += [('ways on, r2', '^(?:[%s\\n]|%s)*$' % x) for x in (('0-9', 'ex|ty'), ('0-9', 'nx|hy'), ('0-9', 'px|gy|bz'), (' ', 'hx|uy|mz|gv'), (' ', 'px|gy|bz'), ('A-J', 'nx|hy'))]
# round 3 (NL=3): the row with its condition; the corpus patterns it moves that no round timed, by engine and scan. Arms lo and st are then one text.
if os.environ.get('NL') == '3':
    P = [('moved', p) for p in (r'(?s)^x(?:(.))*$', r'^(\s+)*$', r'^\s+|\s+$', r'^\s*|\s*$', r'^[\s\x{a0}]+|[\s\x{a0}]+$', r'^\W+|\W+$', r'^\s*\{|\}\s*$', r'^q|\s*?$', r'(?i)^(?:select|union)\b|\bor\s+1=1\s*$', r'^[^,]*$', r'^[^,]*$\n', r'^\s*$\n')]
def counts(m, L):
    """(newlines that lead back to their state before the last byte, visits of states that a newline leads back to, bytes in them) a call"""
    cls, tr, s0 = m; n = cls[10]; back = {s for s in tr if tr[s][n] == s}; r = v = b = 0
    for t in L[:4000]:
        s = s0; p = None
        for j, x in enumerate(t):
            if s < 0: break
            if s in back and s != p: v += 1
            p = s; s = tr[s][cls[x]]
            if p in back and s == p: b += 1; r += x == 10 and j + 1 < len(t)
    k = min(4000, len(L)); return round(r / k, 3), round(v / k, 3), round(b / k, 2)
def one(a):
    n, (kind, p), dirs, O = a; d = '%s/%d' % (O, n); k = ('', p.encode()); lab.SC = d
    try:
        os.makedirs(d); T = {z: fresh.emit(q, k, 'Z' + z[0]) for z, q in zip(('tt', 'ca', 'lo', 'st'), dirs)}
        if T['tt'] is None or 'Zt_targets_' not in T['tt']: return dict(n=n, k=[kind, p], bad='no walker')
        if T['ca'].replace('Zc', 'Zs') == T['st']: return dict(n=n, k=[kind, p], bad='the row does not apply')
        S = {}
        for z, t in T.items(): open('%s/%s.c' % (d, z), 'w', encoding='latin-1').write(t); lab.must('gcc', '-O2', '-w', '-S', '%s/%s.c' % (d, z), '-o', '%s/%s.s' % (d, z)); S[z] = (open('%s/%s.s' % (d, z), encoding='latin-1').read(), 'Z' + z[0])
        arms = {'tt': S['tt'], 'ca': S['ca'], 'cb': S['ca'], 'lo': S['lo'], 'st': S['st'], 'sb': S['st']}; g, off = lab.program('q', arms); os.rename(g, d + '/p')
        for f in os.listdir(d + '/p'): os.link('%s/p/%s' % (d, f), '%s/%s' % (d, f)) if f == 'x0' else None
        m = A.machine(T['tt']); C, few, _ = fresh.texts(d, k, m, random.Random('walkmend %d %s' % (n, p))); cnt = {}
        for z, L in C.items(): A.wr('%s/%s' % (d, z), L); cnt[z] = counts(m, L); lab.must(d + '/x0', 'check', '%s/%s' % (d, z), '3')
        cls, tr, s0 = m; loops = [s for s in tr if tr[s][cls[10]] == s]; sh = []
        for s in loops:
            stay = sum(RATE[b] for b in range(256) if tr[s][cls[b]] == s); on = sum(RATE[b] for b in range(256) if tr[s][cls[b]] not in (s, -1)); sh.append((round(RATE[10] / stay, 4), round(on / (on + stay), 4)))
        return dict(n=n, k=[kind, p], off=off, kinds=list(C), cnt=cnt, share=sh)
    except Exception as e: return dict(n=n, k=[kind, p], bad=repr(e)[:500])
if __name__ == '__main__':
    c, *a = sys.argv[1:]
    if c == 'build':
        *dirs, O = a; os.makedirs(O)
        with ProcessPoolExecutor(10) as X: R = list(X.map(one, [(n, x, dirs, O) for n, x in enumerate(P)], chunksize=1))
        json.dump(R, open(O + '/pop.json', 'w'))
        for x in R: print(x['n'], *x['k'], x.get('bad') or (x['share'], x['cnt']))
    R = [x for x in json.load(open(a[0] + '/pop.json')) if 'bad' not in x] if c != 'build' else []
    if c == 'time':
        out = {}
        for x in R:
            D = lab.run('%s/%d/p' % (a[0], x['n']), x['off'], x['n'], x['kinds'], a[1], check=False, texts='%s/%d' % (a[0], x['n'])); out[x['n']] = [[z, y, v] for (z, y), v in D.items()]
        json.dump(out, open(a[0] + '/raw.json', 'w')); print('load', os.getloadavg())
    if c == 'read':
        D = json.load(open(a[0] + '/raw.json')); print('%-18s %-34s %-16s %-3s %7s %7s %7s | %8s %7s | %8s %6s | %7s %7s | %6s %6s' % ('kind', 'pattern', 'share, on', 'txt', 'returns', 'visits', 'bytes', 'main', 'unit C', 'loops-C', 'step-C', 'twin C', 'twin st', 'wrongC', 'wrongS'))
        for x in R:
            q = {(z, y): [st.median(v[i] for v in V) for i in (0, 2)] for z, y, V in D[str(x['n'])]}
            for z in x['kinds']: f = lambda y, i=0: q[z, y][i]; C = (f('ca') + f('cb')) / 2; print('%-18s %-34s %-16s %-3s %7.3f %7.3f %7.2f | %8.1f %7.1f | %+8.1f %+6.1f | %+7.1f %+7.1f | %6.2f %6.2f' % (x['k'][0], x['k'][1][:34], ' '.join('%.3f,%.3f' % tuple(s) for s in x['share'][:1]), z, *x['cnt'][z], f('tt'), C, f('lo') - C, (f('st') + f('sb')) / 2 - C, f('cb') - f('ca'), f('sb') - f('st'), f('ca', 1), f('st', 1)))
