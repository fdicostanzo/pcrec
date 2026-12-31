"""onewriter2, after the verdict and no part of it: the class that failed (27 cells, kind L, short calls). How many of its calls reach a state at all, and does one hint in the
code BEFORE the first state (h: `start <= start_max` marked unlikely, nothing else) move the difference?   front.py RUNDIR SCRATCH CORE"""
import sys, os, json, re, random, subprocess, statistics as st, collections
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import pop, ana
D, S, CORE = sys.argv[1:4]; os.makedirs(S); X = {x['n']: x for x in json.load(open(D + '/pop.json'))}
ids = [int(r['n']) for r in ana.load(H + '/cells.tsv') if r['kind'] == 'L' and r['ins_t'] <= 45]; calls = walks = 0; per = {}
for n in ids:
    d = '%s/%d' % (S, n); os.makedirs(d); T = {p: open('%s/%d/%s.c' % (D, n, p), encoding='latin-1').read() for p in ('Zt', 'Zu', 'Zs')}
    a = 'if (start <= start_max) do {'; assert T['Zs'].count(a) == 1; T['Zh'] = T['Zs'].replace(a, 'if (__builtin_expect(start <= start_max, 0)) do {').replace('Zs', 'Zh').replace('ZS', 'ZH')
    c = T['Zs'].replace(a, a + ' extern long walks; walks++;'); open(d + '/count.c', 'w', encoding='latin-1').write(c)
    open(d + '/m.c', 'w').write('''#include <stdio.h>
#include <stdint.h>
#include <stddef.h>
long walks; int Zs_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
int main(int c, char **v) { static unsigned char b[1 << 20]; ptrdiff_t o[300][2]; uint32_t k; long n = 0; FILE *f = fopen(v[1], "rb"); while (fread(&k, 4, 1, f) == 1) { if (fread(b, 1, k, f) != k) return 1; Zs_search(b, k, 0, o); n++; } printf("%ld %ld\\n", n, walks); return c == 0; }
''')
    pop.must('gcc', '-O2', '-w', d + '/count.c', d + '/m.c', '-o', d + '/m'); a, b = map(int, pop.must(d + '/m', '%s/%d/L' % (D, n)).split()); calls += a; walks += b; per[n] = (a, b)
    pop.build(d, T, 'D', 10)
print('texts of the 27 cells %d, of them reaching a state %d' % (calls, walks), {n: v for n, v in per.items() if v[1]})
raw = collections.defaultdict(list)
for j in range(10):
    for n in ids:
        r = pop.must('setarch', '-R', 'taskset', '-c', CORE, '%s/%d/x%d' % (S, n, j), 'time', str(j), '30', '60000', 'L', '%s/%d/L' % (D, n))
        for l in r.splitlines(): k, arm, cyc, *_ = l.split('\t'); raw[n, arm].append(float(cyc))
for e in ('dfa', 'vm'):
    v = [n for n in ids if X[n]['engine'] == e]; m = lambda a: st.median(st.median(raw[n, a]) - st.median(raw[n, 'Zt']) for n in v)
    print('%-3s %d cells: median over today: twin %+.2f, new %+.2f, new with the hint %+.2f cycles' % (e, len(v), m('Zu'), m('Zs'), m('Zh')))
