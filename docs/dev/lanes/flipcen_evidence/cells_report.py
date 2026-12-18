#!/usr/bin/env python3
"""flipcen: per-regime verdicts of the C-b1 census cells (THE VERDICT RULE: LOSE > UNDECIDED > PASS > NEUTRAL). usage: cells_report.py cells.out.tsv"""
import sys, csv, collections
rows = [r for r in csv.DictReader(open(sys.argv[1]), delimiter='\t') if r['verdict'] and r['A1'] != 'FAIL']
print('answers differing between arms:', sum(1 for r in rows if r['answers'] != 'same'), 'of', len(rows), 'cells')
print('A/A spread (two runs of arm A, instructions:u): max %.4f, cells with A1 != A2: %d of %d' % (max(max(int(r['A1']), int(r['A2'])) / min(int(r['A1']), int(r['A2'])) for r in rows),
      sum(1 for r in rows if r['A1'] != r['A2']), len(rows)))
for arm in ('B1', 'B2'):
    print('== arm', arm)
    for reg in ('rare', 'dense', 'lit', 'random', 'chunk512'):
        cs = [r for r in rows if r['arm'] == arm and r['regime'] == reg]
        c = collections.Counter(r['verdict'] for r in cs)
        v = 'LOSE' if c['LOSE'] else 'UNDECIDED' if c['UNDECIDED'] else 'PASS' if c['RECOVERED'] else 'NEUTRAL'
        print('  %-9s regime verdict %-8s cells %3d  RECOVERED %3d NEUTRAL %3d LOSE %d UNDECIDED %d' % (reg, v, len(cs), c['RECOVERED'], c['NEUTRAL'], c['LOSE'], c['UNDECIDED']))
    over = [(r['pattern'], r['regime'], r['subject'], r['B/A']) for r in rows if r['arm'] == arm and float(r['B/A']) > 1.0]
    print('  instruction ratios above 1.000 (information):', len(over), over[:12])
print('== per pattern, B2, best/worst ratio across all cells')
by = collections.defaultdict(list)
for r in rows:
    if r['arm'] == 'B2': by[r['pattern']].append(float(r['B/A']))
for p, v in by.items(): print('  %-12s min %.3f max %.3f  cells %d' % (p, min(v), max(v), len(v)))
print('== B1 cells identical to A by construction (gap entry not stated at (b)1):', sorted({r['pattern'] for r in rows if r['arm'] == 'B1'} ))
