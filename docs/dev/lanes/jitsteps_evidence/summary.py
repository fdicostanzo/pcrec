"""jitsteps: the tables of the report from steps.py's output.   summary.py RUN.txt"""
import sys, re
C = {}; P = {}; o = []; arms = []
for l in open(sys.argv[1]):
    m = re.match(r'(\S+) \[(\w+)\] ', l)
    if m: i = m[1]; P[i] = m[2]; o.append(i); continue
    m = re.match(r'  (\S+) +m(\d+) +(\d+) B +(\S+) +cyc/m +(\S+) \( *(\S+?)\.\. *(\S+?)\) +ns +(\S+) +instr +(\S+) +jumps +(\S+) +wrong +(\S+)', l)
    if m: C[i, m[1], m[4]] = [float(x) for x in m.groups()[4:]] + [int(m[2]), int(m[3])]; m[4] in arms or arms.append(m[4])
for t, w in (('1A', 'the record alone'), ('F', 'dense text, 4 KB'), ('G', 'dense text, up to 4,000 records'), ('1L16', 'the record with fields 16 times as long')):
    print('\n%s: cycles a match (dfa2 = the same program compiled again: the noise)\n%-14s %5s' % (w, 'pattern', 'bytes') + ''.join('%8s' % a for a in arms))
    for i in o:
        if (i, t, 'dfa') in C: print('%-14s %5d' % (i, C[i, t, 'dfa'][8] // C[i, t, 'dfa'][7]) + ''.join('%8.0f' % C[i, t, a][0] if (i, t, a) in C else '%8s' % '-' for a in arms))
print('\nthe record alone: gap to the JIT and what each change takes off (k: from the control)\n%-14s %6s %6s | %8s %8s %8s | %s' % ('pattern', 'gap', 'noise', 'passes', 'step', 'both', 'wrong guesses a match: dfa, one pass, runs, JIT'))
for i in o:
    g = lambda a, q=0, t='1A': C[i, t, a][q] if (i, t, a) in C else None
    if g('k') is None: continue
    c = next(a for a in ('c', 'at', 'b') if g(a) is not None); d = next(a for a in ('cd', 'atd', 'bd') if g(a) is not None)
    print('%-14s %6.0f %6.0f | %8.0f %8.0f %8.0f | %5.1f %5.1f %5.1f %5.1f   (%s, d, %s)' % (i, g('dfa') - g('ji'), abs(g('dfa') - g('dfa2')), g('k') - g(c), g('k') - g('d'), g('k') - g(d), g('dfa', 6), g(c, 6), g('d', 6), g('ji', 6), c, d))
print('\ncycles (instructions, jumps) for each further byte of match, fields 8 to 16 times as long; what is left at length 0 of that line is not shown\n%-14s' % 'pattern' + ''.join('%19s' % a for a in ('nc', 'dfa less nc', 'd less walk', 'one pass, runs', 'ji', 'jn')))
for i in o:
    if (i, '1L16', 'dfa') not in C: continue
    n = C[i, '1L16', 'dfa'][8] - C[i, '1L8', 'dfa'][8]; s = lambda a, q: (C[i, '1L16', a][q] - C[i, '1L8', a][q]) / n
    d = next(a for a in ('cd', 'atd', 'bd', 'dfa') if (i, '1L16', a) in C); hasd = (i, '1L16', 'd') in C
    f = lambda v: '%6.2f (%4.1f, %4.1f)' % tuple(v)
    print('%-14s' % i + ''.join('%19s' % x for x in (f([s('nc', q) for q in (0, 4, 5)]), f([s('dfa', q) - s('nc', q) for q in (0, 4, 5)]), f([s('d', q) - s('dfa', q) + s('nc', q) for q in (0, 4, 5)]) if hasd else '-', f([s(d, q) for q in (0, 4, 5)]), f([s('ji', q) for q in (0, 4, 5)]), f([s('jn', q) for q in (0, 4, 5)]))))
