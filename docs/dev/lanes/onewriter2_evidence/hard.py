"""onewriter2: patterns the corpus does not hold, and the sabotage witnesses.   hard.py TRIAL_PCREC OUTDIR [plants]   (OUTDIR fresh)
Every text over the pattern's letters up to a length, every start: today's text, the new text (default and --tune=-2) and libpcre2, all groups.
plants: each rule left out by itself (OW_DROP) on its witness; it has to answer wrongly."""
import sys, os, itertools
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import pop
A = 'ab\n'
WALK = [(r'^ab?', A), (r'^\w+\b', 'ab \n'), (r'^\w+\B', 'ab \n'), (r'^a*\B', 'ab '), (r'^a+\b', 'ab '), (r'(?m)^[^c]*', 'ac\n'), (r'(?m)^(?:bab)*', A), (r'(?m)^\n*^', A), (r'^(?:\n(?m:^))*', A),
        (r'^(?:\n(?m:^)|a)*', A), (r'^[^,]*$', 'a,\n'), (r'^[^,]*$\n', 'a,\n'), (r'^\s*$\n', 'a \n'), (r'^a+(?:$\n)?', A), (r'^a*(?:$\n)?', A), (r'^a+(?:\Z\n)?', A), (r'^[^x]*(?:$x)?', 'ax\n'),
        (r'^(?:a+$\n|a+(?=aa))', A), (r'^(?:a(?=bb)b*|ab*$)', A), (r'^(?:abcd\b|ab(?=cd))', 'abcd e'), (r'\G(?:a+(?=aa)|a+$\n|b)', A), (r'\Ga', A), (r'\Ga|^b', A), (r'\Ga|(?m)^b', A), (r'\G(?:a|\bb)|^c', 'abc '),
        (r'\G\bfoo|^b|\Bo', 'fob '), (r'(?m)a(?:$|\Z)|^b', A), (r'^(?:a|(?m)a(?:$|\Z))', A), (r'(?<=a)\Gb+|^a', 'ab'), (r'^(?<!a)a*\b', 'ab '), (r'(?s)^a.*', A), (r'(?s)^.{4}', A), (r'(?s)^.{4}a', A), (r'(?s)^a.{3}(?:b|\n)$', A),
        (r'(?s)\Ga.{2}b*', A), (r'(?s)^.*(?=.)', A), (r'^(a|ab)(?!b)\Z', A), (r'(?m)^a+$', A), (r'(?m)^a[^b]*b$', A), (r'^.', A), (r'^a{2,4}$', A), (r'^', A), (r'(?m)^', A), (r'\G', A), (r'^$', A), (r'^\z', A), (r'^(?:a*$|b)', A),
        (r'^[bd]*(?:[A]1|[^Abd]2)(?:[A]3|[^A]4)$'.replace('A', r'ace\x01\x05\x09\x11\x13\x20\x22\x30\x41-\x45\x50\x71\x80\x90\xa5\xc0\xd1\xe3\xf0'), 'bax1234'), (r'^(\w+),(\w+)$', 'ab,\n'), (r'^(?:(\w+),)+', 'ab,\n')]
GROUPS = [(r'(?:(a+)$|(a+)\b|(a+))', 'ab \n'), (r'(?:(a)$|(a))(\n|b)', 'abc\n'), (r'(?s)^x(?:(.))*$', 'xa\n'), (r'(x+)(?:abc(y+)?|(a)|(ab))', 'xabcy'), (r'(x+)y*(?:a(?:b(?:c(?:d(z+)?)?)?)?)?', 'xyabcdz'), (r'(\w*)(\W?)\b', 'a \n'), (r'(?:(a+)\b|(a+))', 'ab ')]
# the rule left out: witness, letters, engine, tune
PLANTS = {'1': (r'^a+(?:$\n)?', A), '2': (r'^\w+\B', 'ab '), '3': (r'^[^,]*$\n', 'a,\n'), '4': (r'^(?:\n(?m:^))*', A), '5': (r'^[^,]*$\n', 'a,\n'), '6': (r'\Ga|^b', A), '8': (WALK[-3][0], 'bax1234', '--tune=-2'),
          '9': (r'^a+\b', 'ab '), 'a': (r'(?m)^[^c]*', 'ac\n'), 'd': (r'^(?:abcd\b|ab(?=cd))', 'abcd e'), 'c': (GROUPS[2][0], 'xa\n', '--engine=dfa'), 'e': (GROUPS[6][0], 'ab ', '--engine=dfa'), 'f': (GROUPS[1][0], 'abc\n', '--engine=dfa'),
          'b': (r'^ab?', A), 'g': (r'(x+)(?:a(?:(b)(?:c(d))?)?)?', 'xabcd', '--engine=dfa'), 'h': (GROUPS[3][0], 'xabcy', '--engine=dfa')}
def strings(al): n = next(n for n in range(12, 0, -1) if len(al) ** n <= 1700); return [''.join(x).encode() for z in range(n + 1) for x in itertools.product(al, repeat=z)][:2040]
EX = [b'xabcyy', b'xxyabcdzz', b'xyabc', b'abcde', b'abcd', b'x2b4', b'x2d4', b'a1b4', b'bbx2b4', b'a\nc']
def ask(name, p, al, extra=(), drop=''):
    d = pop.OUT + '/' + name; k = ('', p.encode()); T = {'Zt': pop.emit(pop.W + '/build/pcrec', k, 'Zt', '', extra), 'Zs': pop.emit(pop.EXE, k, 'Zs', 'S', extra, drop)}
    if None in T.values(): return 'refused'
    os.makedirs(d); w = 'attempt' if 'Zt_targets_' in T['Zt'] else 'other scan'
    if '__groups(const' in T['Zt']: w += ', group step'
    pop.build(d, T, 'hard', 1); pop.wr(d + '/all', strings(al)[:2030] + EX)
    try: x, e = pop.ask(d, d + '/all', 300, k)
    except Exception as z: return '%s: WRONG %s' % (w, str(z)[7:120].strip())
    return '%s: %d calls, %d matches, libpcre2 asked %d, differs %d %s' % (w, *x, e[:150])
if __name__ == '__main__':
    pop.EXE, pop.OUT = sys.argv[1:3]; os.makedirs(pop.OUT)
    with ThreadPoolExecutor(6) as X:
        if 'plants' in sys.argv:
            J = [(i, v[0], v[1], v[2:], i) for i, v in PLANTS.items()]
        else: J = [('%s%d%s' % (g, i, 'm' if e2 else ''), p, a, e + e2, '') for g, L, e in (('w', WALK, ()), ('g', GROUPS + [(PLANTS['g'][0], 'xabcd')], ('--engine=dfa',))) for i, (p, a) in enumerate(L) for e2 in ((), ('--tune=-2',))]
        for j, r in zip(J, X.map(lambda j: ask(*j), J)): print('%-5s %-44.44s %-12s %s' % (j[0], j[1], ' '.join(j[3]), r), flush=True)
