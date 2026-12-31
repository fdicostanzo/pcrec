"""timing.py BASE NEW DIR CORE: three patterns whose prefilter came back, cycles per search before and after.

gcc -O2. Each cell: 41 rounds, the two artifacts in turn inside each round, REP searches a round, rdtscp; the median
of a round's cycles per search, with the spread between the 25 % and 75 % rounds beside it.
Texts: prose = 4,000 bytes of words and no match; match = the same with a match at its end;
near = the match with its last byte changed (every piece but the last is there)."""
import random
import subprocess
import sys

B, N, D, CORE = sys.argv[1:5]
PATS = [('c66', '(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}' * 66 + 'c$', 'aaaaa' + 'aaaa' + 'ab' + 'xyzw', 66, 'xc'),
        ('x120', '(a){5,}((a)|ab){4}[^a]{4,20}' * 120 + '(x)$', 'aaaaa' + 'aaaa' + 'wyzw', 120, 'x'),
        ('end66', '(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}' * 66 + '$', 'aaaaa' + 'aaaa' + 'ab' + 'xyzw', 66, 'x')]
C = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <x86intrin.h>
#include "b.h"
#include "n.h"
static unsigned char s[1 << 20]; static ptrdiff_t c1[RB_NCAPS][2], c2[RN_NCAPS][2];
static int cmp(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); size_t n = fread(s, 1, sizeof s, f); fclose(f); (void)argc;
    double t[2][41]; int rc[2] = {0, 0}; unsigned a; long rep = 1;
    uint64_t t0 = __rdtscp(&a); rb_search(s, n, 0, c1); rn_search(s, n, 0, c2); uint64_t one = __rdtscp(&a) - t0;
    rep = 4000000 / (long)(one + 1) + 1;
    for (int r = 0; r < 41; r++) for (int w = 0; w < 2; w++) { int k = (r + w) & 1;
        t0 = __rdtscp(&a);
        for (long i = 0; i < rep; i++) rc[k] = k ? rn_search(s, n, 0, c2) : rb_search(s, n, 0, c1);
        t[k][r] = (double)(__rdtscp(&a) - t0) / (double)rep; }
    for (int k = 0; k < 2; k++) { qsort(t[k], 41, sizeof(double), cmp); printf("%s rc %d  %.0f (%.0f..%.0f)   ", k ? "after" : "before", rc[k], t[k][20], t[k][10], t[k][30]); }
    printf("bytes %zu rep %ld\n", n, rep); return 0; }
'''
R = random.Random(285)
words = 'the quick banana ran back to a small harbour and called again about data abacus maps extra text'.split()
prose = ''
while len(prose) < 4000:
    prose += R.choice(words) + ' '
for name, p, piece, n, end in PATS:
    d = '%s/%s' % (D, name)
    subprocess.run(['mkdir', '-p', d], check=True)
    for b, x, pre in ((B, 'b', 'rb'), (N, 'n', 'rn')):
        subprocess.run([b, '-p', pre, '--features', 'all', '-o', '%s/%s.c' % (d, x), '--pattern', p], check=True, capture_output=True)
        print(name, x, [l.split(None, 2)[2].strip() for l in open('%s/%s.c' % (d, x), errors='replace')
                        if '_VM_PREFILTER "' in l or '_UNROLL_K ' in l and l.startswith('#define')])
    open(d + '/t.c', 'w').write(C)
    ps = [subprocess.Popen(['gcc', '-O2', '-w', '-c', '-o', '%s/%s.o' % (d, x), '%s/%s.c' % (d, x)]) for x in 'bnt']
    if any(q.wait() for q in ps):
        sys.exit('gcc failed')
    subprocess.run(['gcc', '-o', d + '/t', d + '/b.o', d + '/n.o', d + '/t.o'], check=True)
    m = piece * n + end
    for tn, s in (('prose', prose), ('match', prose + m), ('near', prose + m[:-1] + 'a')):
        open(d + '/s', 'w').write(s)
        print(name, tn, subprocess.run(['taskset', '-c', CORE, d + '/t', d + '/s'], capture_output=True, text=True).stdout.strip(), flush=True)
print('TIMING DONE')
