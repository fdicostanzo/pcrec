"""question 1, which address counts: the first state's label (where jumps to it land) or its own jump.   which_bits.py N KINDS CORE   main's text and the mend's, all states on 64, the first state's label `a` bytes on and its jump `b` bytes on (b: nops behind the label)"""
import sys
from lab import *
n, kinds, core = int(sys.argv[1]), sys.argv[2].split(','), sys.argv[3]; A = {}; W = {}
for p, who in (('Zt', 'main'), ('Zm', 'mend')):
    w = Walk(rd(n, p), p); q = where(w.s, w); print(who, 'first state', q[w.first], 'others: label mod 16', dict(collections.Counter(v[0] % 16 for l, v in q.items() if l != w.first)), 'jump mod 16', dict(collections.Counter(v[1] % 16 for l, v in q.items() if l != w.first)))
    j = q[w.first][1] - q[w.first][0]
    for i, (a, b) in enumerate([(0, 0), (8, 8), (0, 8), (8, 0), (0, 4), (8, 4)]):
        lay = {l: 2048 + 64 * k for k, l in enumerate(w.blocks)}; s = w.text(lay); lab = '\n%s:\n\tendbr64\n' % w.first; k0 = s.index(lab)
        # the label a on; the jump stays where b says: nops (one instruction) in front of it, or the label's block starts later
        pre = '\n\t.skip %d, 0x90' % a if a else ''; gap = (b - a) % 16; nop = '\t.nops %d\n' % gap if gap else ''
        e = s.index('\tjmp\t*', k0); s = s[:k0] + pre + s[k0:e] + nop + s[e:]; k = p[1] + chr(97 + i); A[k] = (s, p); W[k] = '%s, label %d on, jump %d on%s' % (who, a, (a + gap), ' (a nop)' if gap else '')
    i = w.s.index('\n%s:\n\tendbr64\n' % w.first) + 1; s = w.s[:i] + '\t.skip 8, 0x90\n' + w.s[i:]; A[p[1] + 'z'] = (s, p); W[p[1] + 'z'] = who + ", gcc's text, first state 8 on"; q = where(s, w); print('   the same with .skip 8:', q[w.first], dict(collections.Counter((v[0] % 16, v[1] % 16) for l, v in q.items() if l != w.first)))
    A[p[1] + 'y'] = (w.s, p); W[p[1] + 'y'] = who
d, off = program('bits%d' % n, A); show(run(d, off, n, kinds, core), kinds, W)
