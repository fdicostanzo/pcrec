"""onewriter: the one-pass machines of three patterns by the tag study's model (tagdesign_evidence/tagmodel.py): each step with its writes, each end with its reading.   model.py"""
import sys, os
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../tagdesign_evidence']
import tagmodel as M
N = M.NFA
def show(p, anch):
    M.NFA = lambda a, b, anchored=True: N(a, b, anchored=anch)
    m = M.Mach(p, '', tagged=True, retry=False); M.NFA = N
    nm = lambda c: ''.join(chr(b) for b in m.by[c] if 32 < b < 127)[:12] or 'other'
    print('\n%s  %s start: %d states, %d registers' % (p.decode(), 'known' if anch else 'any', m.n, m.nregs))
    for a, bs in enumerate(m.sigs):
        if a in m.init: print('  start (byte before: %s) -> %r' % ('any' if len(bs) > 200 else bs[:3], m.init[a]))
    for i in range(m.n):
        for c in range(m.K):
            if m.tr[i][c]: print('  %d --%s--> %d  writes: %s' % (i, nm(c), m.tr[i][c][0], M.ops(m.tr[i][c][1], ' ').replace('\n', ' ').strip() or '-'))
        for c, v in m.fin[i].items(): print('  %d may end before %s: %r' % (i, c if isinstance(c, str) else nm(c), v))
for p, a in ((rb'^(\w+),(\w+)$', True), (rb'(\w+)=(\w+)', False), (rb'(\w+)=(\w+);', False), (rb'^(?:(\w+),)+', True)): show(p, a)
