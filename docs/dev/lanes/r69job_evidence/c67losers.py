#!/usr/bin/env python3
"""c67losers.py COVCHOICE_EVIDENCE OUT.tsv: the population of walk_bound.md rev 3 §4.4's second listing, "covchoice's C67 losers"
(lane r69job). READS a committed record only (covchoice_evidence/rows.tsv and times.gcc.cells.tsv.gz, R-67's text on covchoice's
night, 2026-12-31); it times nothing and reads no time of R-69's text.

covchoice's count (reading.gcc.txt, `C67 walk nat 118 | slower 31 ( 40 patterns)`) comes from reading.py's tally(): per walk unit,
diff = natural mean of C67 - COV; noise = max(|UNA2 - UNA| natural mean, the half range over the four placements of the
per-placement diff, 0.05); SLOWER when diff > noise. The cells file keeps each arm's placement min and max, not the per-placement
diff, so the half range is read as the mean over the natural texts of (C67's placement range + COV's) / 2: an UPPER bound of the
diff's half range. The CONTROL: this reading must give covchoice's printed 31 units and 40 patterns, or the script stops (exit 1).
Writes OUT.tsv: id args c67loser pattern_esc, one row per walk unit with a C67 arm (args as pcrec takes them: `-i`, `-e utf8`)."""
import csv, gzip, statistics as st, sys

E, out = sys.argv[1:3]
NAT = ('prose', 'log', 'source', 'records')
R = {r['id']: r for r in csv.DictReader(open(E + '/rows.tsv', encoding='latin-1'), delimiter='\t', quoting=3) if r['arms'] != '-'}
F, MN, MX = {}, {}, {}
for r in csv.DictReader(gzip.open(E + '/times.gcc.cells.tsv.gz', 'rt', encoding='latin-1'), delimiter='\t', quoting=3):
    k = (r['id'], r['text'].replace('.set', ''), r['arm'])
    F[k], MN[k], MX[k] = float(r['cycles']), float(r['min']), float(r['max'])
W = [i for i in sorted(R) if R[i]['group'] == 'pop' and R[i]['form'] == 'walk']
rows, slow = [], set()
for i in W:
    ts = [t for t in NAT if (i, t, 'C67') in F and (i, t, 'COV') in F]
    if not ts:
        continue
    d = st.mean(F[i, t, 'C67'] - F[i, t, 'COV'] for t in ts)
    hr = st.mean(((MX[i, t, 'C67'] - MN[i, t, 'C67']) + (MX[i, t, 'COV'] - MN[i, t, 'COV'])) / 2 for t in ts)
    n = max(abs(st.mean(F[i, t, 'UNA2'] - F[i, t, 'UNA'] for t in ts)), hr, .05)
    if d > n:
        slow.add(i)
    a = [x for x, on in (('-i', R[i]['icase'] == '1'), ('-e utf8', R[i]['enc'] == 'utf8')) if on]
    rows.append((i, ' '.join(a) or '-', 'y' if i in slow else 'n', R[i]['pattern_esc']))
pat = sum(int(R[i]['weight']) for i in slow)
print('c67losers: walk units with C67 %d, slower %d (%d patterns); covchoice printed 118, 31 (40)' % (len(rows), len(slow), pat))
if (len(rows), len(slow), pat) != (118, 31, 40):
    sys.exit('c67losers: CONTROL FAILED: the reading does not give covchoice\'s printed counts')
with open(out, 'w', encoding='latin-1') as f:
    f.write('id\targs\tc67loser\tpattern_esc\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
print('c67losers: wrote %s (%d rows, %d losers)' % (out, len(rows), len(slow)))
