"""The refusal after `sel1-collapse`, at shipped limits: what today's compiler does,
what trial.diff's does, and what --engine=vm gives. argv: TODAY FIXED SCRATCHDIR.
Then, for the four patterns that compile today only at another dial position, the
instructions of a find-all over 60,000 bytes (gcc -O2, callgrind; no timing)."""
import os, random, re, subprocess, sys
today, fixed, C = sys.argv[1:4]
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../lib')
R = 'mnop0123456789ABCDEF'
def br(a, xy, c, n): return a + xy + '*' + c + xy * n
WIT = [('byte', q + 'x[ab]*a[ab]{15}y|' + br('z', '[ab]', 'a', 11) + 'w|' + br('v', '[cd]', 'c', 11) + 'w|'
        + br('u', '[ef]', 'e', 11) + 'w|' + R + ')+q') for q in ('(', '(?:')]
MOVE = [r'(\p{L}{1,160}) \p{Lu}', r'\b\p{L}{1,160}\b\p{P}', r'(?:\p{L}{1,50} ){3}', r'(?:\p{L}{1,80} ){2}\p{Lu}']
REFUSED = [r'(\p{L}{1,80})\p{P}? (\p{Lu}\p{L}{1,80})', r'\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}',
           r'(\p{L}{1,64})\p{N}{1,64}@(\p{L}{1,64})']
def comp(b, enc, p, out, *o):
    r = subprocess.run([b, '--features', 'all', '-p', 'rx', '-e', enc, *o, '-o', out, '--pattern', p],
                       capture_output=True, timeout=120)
    if r.returncode: return 'REFUSED ' + re.search(r'pcrec: (pattern.*?\))', r.stderr.decode('latin-1'))[1]
    t = open(out, 'rb').read().decode('latin-1')
    return '%d bytes, %s, prefilter %s' % (len(t), *(re.search('_%s "(.*)"' % k, t)[1] for k in ('ENGINE_SEL', 'VM_PREFILTER')))
for enc, p in WIT + [('utf8', p) for p in REFUSED + MOVE]:
    print(enc, p)
    for n, b, o in (('today', today, ()), ('fixed', fixed, ()), ('--engine=vm', today, ('--engine=vm',))):
        print('   %-12s' % n, comp(b, enc, p, C + '/x.c', *o), flush=True)
random.seed(1)
def word(): return ''.join(random.choice('eeeaaiinnrstlodughcmäöüéжи') for _ in range(random.randint(2, 9)))
def text(it): return ' '.join(it).encode()[:60000].decode('utf8', 'ignore').encode()
T = {'prose': text((word().capitalize() if random.random() < .12 else word()) + random.choice(['', '', '', '', ',', '.']) for _ in range(9000)),
     'digits': text(str(random.randint(1, 99999)) for _ in range(11000)), 'lower': text(word() for _ in range(9000))}
for n, t in T.items(): open(C + '/' + n, 'wb').write(t)
open(C + '/d.c', 'w').write('''#include <stdio.h>
#include "rx.h"
int main(int c, char **v) { static unsigned char b[1 << 17]; FILE *f = fopen(v[1], "rb"); size_t n = fread(b, 1, sizeof b, f), p = 0;
long m = 0; ptrdiff_t cap[RX_NCAPS][2]; int r = 0;
while (p <= n && (r = (int)rx_search(b, n, p, cap)) > 0) { m++; p = cap[0][1] > (ptrdiff_t)p ? (size_t)cap[0][1] : p + 1; }
printf("%ld matches, last answer %d", m, r); }''')
for i, p in enumerate(MOVE):
    print(p)
    for n, b in (('today', today), ('fixed', fixed)):
        d = '%s/%d%s' % (C, i, n); os.makedirs(d, exist_ok=True)
        comp(b, 'utf8', p, d + '/rx.c')
        subprocess.run(['gcc', '-O2', '-I' + d, '-I' + LIB, '-o', d + '/a', C + '/d.c', d + '/rx.c'], check=True)
        for t in T:
            r = subprocess.run(['valgrind', '--tool=callgrind', '--callgrind-out-file=/dev/null', d + '/a', C + '/' + t],
                               capture_output=True, text=True, timeout=300)
            print('   %-6s %-7s %14s instructions, %s' % (n, t, '{:,}'.format(int(re.search(r'Collected : (\d+)', r.stderr)[1])), r.stdout), flush=True)
