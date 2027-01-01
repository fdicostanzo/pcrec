"""walkerc: onewriter2's hard.py for two compilers: every text over the pattern's letters up to a length, every start and three beyond the end (AddressSanitizer, no byte behind the text), all groups: today's text, the new one and libpcre2, at the default
and at --tune=-2.   hard_new.py BASEDIR NEWDIR OUTDIR   (OUTDIR fresh)"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import arms, kinds as K, hard
arms.CHECK = True; hard.pop.build = arms.build
B, N, O = sys.argv[1:4]
hard.pop.emit = lambda exe, k, pre, form, extra=(), drop='': K.emit((N if form else B) + '/pcrec', k, pre, extra)
hard.pop.EXE, hard.pop.OUT = N, O; os.makedirs(O)
J = [('%s%d%s' % (g, i, 'm' if e2 else ''), p, a, e + e2) for g, L, e in (('w', hard.WALK, ()), ('g', hard.GROUPS + [(hard.PLANTS['g'][0], 'xabcd')], ('--engine=dfa',))) for i, (p, a) in enumerate(L) for e2 in ((), ('--tune=-2',))]
with ThreadPoolExecutor(8) as X:
    for j, r in zip(J, X.map(lambda j: hard.ask(*j), J)): print('%-5s %-44.44s %-26s %s' % (j[0], j[1], ' '.join(j[3]), r), flush=True)
