"""walkfix R-9 (d): why main's VM beats the DFA on long texts of a list of 500 words, and whether it does for shorter lists.   endword.py MAIN NEW SCRATCH   (MAIN, NEW hold pcrec)
Instructions and wrongly guessed branches a byte (perf stat, no cycles), `^.*(N words)`, 256 texts of 2,600 letters of prose, 41 passes less 1 pass: the word at the end, at the start, nowhere.
Arms: the DFA of NEW, the DFA of MAIN (`-`: main has none), the VM of MAIN (--engine=vm)."""
import os, re, subprocess, sys, random
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../freshtext_evidence', H + '/../placed_evidence', H + '/../walkerc_evidence', H + '/../wordcause_evidence']
import most
import job121, wc
MAIN, NEW, D = sys.argv[1:4]; os.makedirs(D, exist_ok=True)
DRV = r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
int rx_search(const unsigned char *s, size_t n, size_t from, ptrdiff_t (*c)[2]);
int main(int ac, char **av) { static unsigned char b[1 << 20]; static size_t at[300]; int k = 0; long hit = 0; FILE *f = fopen(av[1], "rb"); size_t n = fread(b, 1, sizeof b, f);
 at[0] = 0; for (size_t i = 0; i < n; i++) if (b[i] == '\n') at[++k] = i + 1;
 for (int r = 0; r < atoi(av[2]); r++) for (int i = 0; i < k; i++) { ptrdiff_t c[1][2]; hit += rx_search(b + at[i], at[i + 1] - at[i] - 1, 0, c) == 1; }
 printf("%ld\n", hit); return ac < 0; }'''
open(D + '/drv.c', 'w').write(DRV)
R = random.Random(5); W5 = most.words('any first letter')
def count(x, f, n):
    r = subprocess.run(['perf', 'stat', '-x,', '-e', 'instructions:u,branch-misses:u', x, f, str(n)], capture_output=True, text=True)
    return [int(l.split(',')[0]) for l in r.stderr.strip().split('\n')[:2]], int(r.stdout)
print('%5s %-8s' % ('words', 'word is'), *['%-26s' % a for a in ('new DFA: instr, wrong', 'main DFA', 'main VM')])
for n in (8, 100, 200, 500):
    ws = W5[:n]; p = '^.*(?:%s)' % '|'.join(ws); rx = re.compile(p); prose = [q for q in wc.pieces(False, 2000, 2600, 2) if not rx.match(q)][:256] if n < 500 else None
    if not prose or len(prose) < 64: prose = [rx.sub('', q) for q in wc.pieces(False, 256, 2600, 2)]; prose = [re.sub('|'.join(ws), lambda m: '.' * len(m[0]), q) for q in wc.pieces(False, 256, 2600, 2)]
    T = {'at end': [q[:-9] + R.choice(ws)[:9] for q in prose], 'at start': [R.choice(ws) + q[9:] for q in prose], 'nowhere': prose}; X = {}
    for a, cmd in (('new', [NEW + '/pcrec']), ('dfa', [MAIN + '/pcrec']), ('vm', [MAIN + '/pcrec', '--engine=vm'])):
        c = '%s/%s%d.c' % (D, a, n); subprocess.run([*cmd, '-p', 'rx', '--features', 'all', '-e', 'byte', '-o', c, '--pattern', p], check=True, capture_output=True)
        if a != 'vm' and '#define RX_ENGINE "dfa"' not in open(c).read(): continue
        X[a] = c[:-2]; subprocess.run(['gcc', '-O2', '-w', D + '/drv.c', c, '-o', X[a]], check=True)
    for k, L in T.items():
        f = '%s/%s%d.txt' % (D, k.replace(' ', ''), n); open(f, 'w').write('\n'.join(L) + '\n'); by = sum(map(len, L)) * 40; row = []; hits = set()
        for a in ('new', 'dfa', 'vm'):
            if a not in X: row.append('-'); continue
            (i1, m1), h = count(X[a], f, 1); (i2, m2), _ = count(X[a], f, 41); hits.add(h); row.append('%.2f, %.3f' % ((i2 - i1) / by, (m2 - m1) / by))
        assert len(hits) == 1; print('%5d %-8s' % (n, k), *['%-26s' % r for r in row], 'matches %d of %d' % (hits.pop(), len(L)))
