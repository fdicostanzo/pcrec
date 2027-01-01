"""python3 -I mklist69b.py OUT: writes timed69b.tsv, the ONE list R-69 v2's timing reads (lane r69bt; r69bt_rulings.md item 4 and the
brief's step 3), from three committed lists, and prints its counts and sha256. Reads no time.
  fresh  fresh69b.tsv (this dir; 13 columns), every row, in its order: the JUDGED rows.
  seen   r69list_evidence/fresh69.tsv (11 columns) and r69zero_evidence/fresh69z.tsv (12 columns), every row, in their order: the
         SEEN rows, timed beside the fresh ones and PRINTED in their own block, never judged and in no null. fresh69.tsv has no
         `wt` (written `-`); `cls` is z when d = w = 0, wd when w > d, `-` otherwise (its 2 rows with w = d = 2), from its own columns.
Columns: id src cmps pattern_esc args stratum freq share d w bits wt cls set. The ids (b, g, z) do not collide."""
import collections, hashlib, os, sys

H = os.path.dirname(os.path.abspath(__file__))
LANES = os.path.dirname(H)


def rows(p):
    return [l.rstrip('\n').split('\t') for l in open(p, encoding='latin-1') if l.strip()]


def cls(d, w):
    if not (d.isdigit() and w.isdigit()):
        return '-'
    d, w = int(d), int(w)
    return 'z' if d == w == 0 else 'wd' if w > d else '-'


out = []
for r in rows(H + '/fresh69b.tsv'):
    assert len(r) == 13, r[0]
    out.append(r + ['fresh'])
for r in rows(LANES + '/r69list_evidence/fresh69.tsv'):
    assert len(r) == 11, r[0]
    out.append(r + ['-', cls(r[8], r[9]), 'seen'])
for r in rows(LANES + '/r69zero_evidence/fresh69z.tsv'):
    assert len(r) == 12 and cls(r[8], r[9]) == 'z', r[0]
    out.append(r + ['z', 'seen'])
ids = [r[0] for r in out]
assert len(ids) == len(set(ids)), 'an id repeats'
b = ''.join('\t'.join(r) + '\n' for r in out).encode('latin-1')
open(sys.argv[1], 'wb').write(b)
print('set x cls', sorted(collections.Counter((r[13], r[12]) for r in out).items()))
print('rows', len(out), 'sha256', hashlib.sha256(b).hexdigest())
