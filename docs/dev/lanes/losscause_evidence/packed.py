"""question 1 and 3: gcc's alignment between the states taken out, on main and on the mend, and the same asked of gcc in C (an attribute of the walk's function).   packed.py N KINDS CORE"""
import sys
from edits import *
def packed(s, p):
    i = s.index('\n%s__search:' % p); j = s.index('\t.size\t%s__search' % p, i); return s[:i] + re.sub(r'(?:\t\.p2align [^\n]*\n)+(?=\.L\d+:\n\tendbr64)', '', s[i:j]) + s[j:]
def attr(c, p):
    h = 'int %s__search(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*capture_spans)[2])\n{' % p; i = c.index(h); i = c.rfind('static', 0, i); return c[:i] + '__attribute__((optimize("align-labels=1", "align-jumps=1", "align-loops=1")))\n' + c[i:]
n, kinds, core = int(sys.argv[1]), sys.argv[2].split(','), sys.argv[3]; A, W = four(n); del A['bb'], W['bb']
def add(k, t, name): A[k] = t; W[k] = name
t, m = rd(n, 'Zt'), rd(n, 'Zm'); add('tp', (packed(t, 'Zt'), 'Zt'), 'main, states packed'); add('ma', (m, 'Zm'), 'mend'); add('mb', (m, 'Zm'), 'mend, twin'); add('mp', (packed(m, 'Zm'), 'Zm'), 'mend, states packed'); add('mq', cc(attr(src(n, 'Zm'), 'Zm'), 'Zm'), 'mend, packed by gcc (attribute)')
b = rd(n, 'Zb'); i = b.index('\nZb__search:'); j = b.index('\t.size\tZb__search'); add('bp', (b[:i] + re.sub(r'(?:\t\.p2align [^\n]*\n)+(?=\.L\d+:\n)', '', b[i:j]) + b[j:], 'Zb'), 'unit C, no alignment inside the walk')
if n == 943:
    o = q943()[1]['oa'][0]; add('oa', (o, 'Zm'), 'mend, own jump'); add('op', (packed(o, 'Zm'), 'Zm'), 'mend, own jump, states packed')
i = A['mq'][0]; i = i[i.index('\nZm__search:'):]; i = i[:i.index('\t.size')]; print('PATTERN', n, 'alignments left by gcc under the attribute:', i.count('.p2align'), 'of', (lambda z: z[z.index('\nZm__search:'):z.index('\t.size\tZm__search')].count('.p2align'))(m))
d, off = program('packed%d' % n, A)
for z in kinds: must(d + '/x0', 'check', '%s/%d/%s' % (P, n, z), '1')
if core != '-': show(run(d, off, n, kinds, core, check=False), kinds, W)
