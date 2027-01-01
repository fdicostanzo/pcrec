"""onewriter2: the class that failed the marks, cell by cell.   short_l.py CELLS.tsv"""
import sys, os
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import ana
C = ana.load(sys.argv[1])
v = [r for r in C if r['kind'] == 'L' and r['ins_t'] <= 45]
for r in sorted(v, key=lambda r: r['cyc_s'] - r['cyc_t']):
    print('%d %s %s %-44s copy %d  cycles t u s n %6.1f %6.1f %6.1f %6.1f  instructions t s n %3.0f %3.0f %3.0f  spread t s %4.0f %4.0f' % (r['n'], r['engine'], r['start'], r['pattern'][:44], r['copy'], r['cyc_t'], r['cyc_u'], r['cyc_s'], r['cyc_n'], r['ins_t'], r['ins_s'], r['ins_n'], r['spread_t'], r['spread_s']))
print('cells', ' '.join('%d:L' % r['n'] for r in v))
