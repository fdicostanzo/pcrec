#!/usr/bin/env python3
"""stack.py WORK TREE.. : high water of pcrec_compile's C stack on every row of
tests/growth/depth_families.tsv at depth 250, on an 8 MB thread, a column a tree
(built, default flags). OVER: past the 442,368-byte budget; MARGIN: under 1.2 times."""
import re, subprocess, sys
W, trees = sys.argv[1], sys.argv[2:]
g = lambda s: '' if s == '-' else s
def pf(s, l): return s.replace('\\\\', '\\').replace('%d', str(l)) if '%' in s else s
for k, t in enumerate(trees):
    subprocess.run(['gcc', '-O2', '-g', '-std=gnu11', '-I%s/lib' % t, '-I%s/src' % t, '-o', '%s/gd%d' % (W, k),
                    t + '/tests/growth/growth_driver.c', t + '/build/libpcrec.a', '-lpthread'], check=True)
out = []
for l in open(trees[-1] + '/tests/growth/depth_families.tsv'):
    if l.startswith('#') or not l.strip(): continue
    n, pre, o, core, cl, post, feat, eng = l.rstrip('\n').split('\t'); N = 250
    c = g(core); c = ''.join(pf(c, i) for i in range(1, N + 1)) if '%d' in c else c
    open(W + '/pf', 'w').write(g(pre) + ''.join(pf(g(o), i) for i in range(1, N + 1)) + c + g(cl) * N + pf(g(post), N))
    r = [n]
    for k in range(len(trees)):
        q = subprocess.run(['%s/gd%d' % (W, k), 'one', '0', '8388608', '0', feat, eng, W + '/pf'],
                           capture_output=True, text=True, errors='replace')
        m = re.search(r'rc=(-?\d+) hw=(\d+)', q.stdout)
        r.append(int(m[2]) if m else -1)
    out.append(r)
for r in sorted(out, key=lambda r: -r[-1]):
    print(*r, 'OVER' if r[-1] > 442368 else 'MARGIN' if r[-1] * 1.2 > 442368 else '', sep='\t')
