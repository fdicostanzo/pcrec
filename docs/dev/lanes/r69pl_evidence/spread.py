#!/usr/bin/env python3
"""r69pl spread.py CELLS.TSV: per arm, how much a cell's four placement figures spread (max/min - 1), read from a timing
job's per-placement cells (R-67's r67time_result/cells.tsv shape: id, text, arm, 4 figures). A PINNED arm's four figures
agree to noise; a moving arm's do not. Prints, per arm, the share of cells whose spread is over 2 %, 5 % and 10 %."""
import csv, sys, collections
c = collections.defaultdict(list)
for r in csv.reader(open(sys.argv[1]), delimiter='\t'):
    if r[0] == 'id': continue
    v = [float(x) for x in r[3].split()]
    c[r[2]].append(max(v) / min(v) - 1)
for a, s in sorted(c.items()):
    n = len(s)
    print('%s cells %d  spread>2%% %.1f%%  >5%% %.1f%%  >10%% %.1f%%  median %.2f%%' % (a, n, *(100 * sum(x > t for x in s) / n for t in (.02, .05, .10)), 100 * sorted(s)[n // 2]))
