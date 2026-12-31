"""onewriter3 (r436 G4): the class that failed, by engine, from both runs that are committed cell by cell; ana.py's statistic: the median of new less today, less the twin's.   by_engine.py"""
import os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import ana
for f in ('cells.tsv', 'cells_again.tsv'):
    C = [r for r in ana.load(H + '/' + f) if r['kind'] == 'L' and r['ins_t'] <= 45]
    for name, v in (('all', C), ('DFA', [r for r in C if r['engine'] == 'dfa']), ('VM', [r for r in C if r['engine'] == 'vm'])):
        t = sorted(r['cyc_t'] for r in v); print('%-16s %-3s %2d cells: free to be copied %+.2f cycles (%+.1f %%); body out of line %+.2f (%+.1f %%); today %.1f to %.1f cycles a call, median %.1f' % (f, name, len(v), ana.over(v, 's'), 100 * ana.over(v, 's', ana.part), ana.over(v, 'n'), 100 * ana.over(v, 'n', ana.part), t[0], t[-1], t[len(t) // 2]))
