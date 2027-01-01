"""question 1, the low bits.   lowbits.py table                 the ten lists and the two beside them: low four bits of the first state's label and of the others, in main and in the mend, beside job 115's wrong guesses
   lowbits.py N KINDS CORE     the mend as gcc places it, its first state 8 on, every state's low bits drawn apart, and with no alignment between the states; main the same"""
import sys, csv, collections
from lab import *
def packed(s, p):
    i = s.index('\n%s__search:' % p); j = s.index('\t.size\t%s__search' % p, i); return s[:i] + re.sub(r'(?:\t\.p2align [^\n]*\n)+(?=\.L\d+:\n\tendbr64)', '', s[i:j]) + s[j:]
def skip(w, l, k):
    """gcc's text with `k` bytes more in front of block l, and the blocks behind it back on their alignment"""
    i = w.s.index('\n%s:\n\tendbr64\n' % l) + 1; return w.s[:i] + '\t.skip %d, 0x90\n' % k + w.s[i:]
def low(w):
    q = where(w.s, w); f = q[w.first][0] % 16; o = collections.Counter(q[l][0] % 16 for l in w.blocks if l != w.first); return f, o
if sys.argv[1] == 'table':
    R = list(csv.reader(open('/var/tmp/pcrec-pcrec/scratch/placed/CELLS115.tsv'), delimiter='\t')); C = [dict(zip(R[0], r)) for r in R[1:]]
    for n in [*range(191, 201), 943, 945]:
        t, m = Walk(rd(n, 'Zt'), 'Zt'), Walk(rd(n, 'Zm'), 'Zm'); print(n, 'first state, and the others by low four bits: main %d, %s; mend %d, %s' % (low(t)[0], dict(low(t)[1]), low(m)[0], dict(low(m)[1])))
        print('     ' + '; '.join('%s guesses %s > %s, cycles %.0f > %.0f' % (d['kind'], d['wrong_t'], d['wrong_m'], float(d['cyc_t']), float(d['cyc_m'])) for d in C if int(d['n']) == n and d['kind'] != 'E'))
    sys.exit()
n, kinds, core = int(sys.argv[1]), sys.argv[2].split(','), sys.argv[3]; A = {}; W = {}
def add(k, s, p, name): A[k] = (s, p); W[k] = name
for p, who in (('Zt', 'main'), ('Zm', 'mend')):
    w = Walk(rd(n, p), p); a = p[1]; add(a + 'a', w.s, p, who); add(a + 'b', w.s, p, who + ', twin'); add(a + 'e', skip(w, w.first, 8), p, who + ', first state 8 on')
    at = lambda f: {l: 2048 + 64 * i + f(i, l) for i, l in enumerate(w.blocks)}
    add(a + 'z', w.text(at(lambda i, l: 0)), p, who + ', all on 64'); add(a + 'y', w.text(at(lambda i, l: 8 * (l == w.first))), p, who + ', all on 64, first 8 on')
    add(a + 'q', w.text(at(lambda i, l: 4 * (i % 4))), p, who + ', low bits 0 4 8 12 in turn'); add(a + 's', w.text(at(lambda i, l: i % 16)), p, who + ', low bits 0 to 15 in turn'); add(a + 'p', packed(w.s, p), p, who + ', states packed')
d, off = program('lowbits%d' % n, A); D = run(d, off, n, kinds, core); print('PATTERN', n); show(D, kinds, W)
