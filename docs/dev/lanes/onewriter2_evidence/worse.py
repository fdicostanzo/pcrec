"""onewriter2: the one cell worse twice, `(?i:\\G)*` find-all. h: the new text with gcc's change of a branch into a conditional move switched off, nothing else.   worse.py RUNDIR SCRATCH CORE"""
import sys, os, statistics as st, collections
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import pop
D, S, CORE = sys.argv[1:4]; n = 372; d = '%s/%d' % (S, n); os.makedirs(d); T = {p: open('%s/%d/%s.c' % (D, n, p), encoding='latin-1').read() for p in ('Zt', 'Zu', 'Zs')}
T['Zh'] = '#pragma GCC optimize("no-if-conversion","no-if-conversion2","no-ssa-phiopt")\n' + T['Zs'].replace('Zs', 'Zh').replace('ZS', 'ZH'); pop.build(d, T, 'W', 10); raw = collections.defaultdict(list)
for p in ('Zt', 'Zs', 'Zh'): print(p, 'conditional moves in the search:', pop.must('objdump', '-d', d + '/%s.o' % p).split('_search>:')[1].split('\n\n')[0].count('cmov'))
for j in range(10):
    for l in pop.must('setarch', '-R', 'taskset', '-c', CORE, '%s/x%d' % (d, j), 'time', str(j), '30', '60000', 'T', '%s/%d/T' % (D, n)).splitlines(): k, a, c, i, *_ = l.split('\t'); raw[a].append((float(c), float(i)))
for a, v in raw.items(): print(a, 'cycles %.0f, instructions %.0f' % (st.median(z[0] for z in v), st.median(z[1] for z in v)))
