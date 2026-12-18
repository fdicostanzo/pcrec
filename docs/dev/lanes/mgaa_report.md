# mgaa report: memgate rungs flip on matrix/lookbehind.plus.last.litalt@250 cap 2M

## Verdict
Case 2. The flip does NOT occur in A/A; it is a deterministic A/B difference between the two
binaries (the kit legs' base side vs its tree side). memgate's verdict (MOVED) is correct. No
rule change, no fix (per brief).

## A/A runs
- Two builds of main a69634a69 (scratch A1 by --tree, A2 by --ref HEAD), the cell's four rungs
  (2M, 8M, 32M, 128M), 12 repetitions each: 48/48 identical. 2M = "out of memory" on both
  sides every time; 8M+ = "pattern too large" on both.
- The kit's own two sides (/var/tmp/pcrec-pcrec/memgate/base vs /tree, still on disk), 12
  repetitions: 12/12 the same flip (2M: base OOM, tree too-large). Deterministic.
- A1 (current main) matches the kit's base side (OOM at 2M).

## Cause
Minimal repro (gdrv args from the population; pattern 3503 bytes written by memgate under
out/pat/cell_matrix_lookbehind.plus.last.litalt@250.pat):
  gdrv one 2097152 442368 1 all 0 PAT
  base: msg=out of memory compiling this pattern ...
  tree: msg=pattern too large: nested bounded repeats would replicate a body 262144 times (limit 131072) ...
Both report hw=209448. Requested peak (mg_peak, same pattern, uncapped) differs: base 1502346 B,
tree 1435544 B (-66802 B). So the tree side reaches the too-large check with less memory
requested, and at a 2M RLIMIT_DATA the base side runs out before it gets there. This is a
real behaviour/footprint difference in the kit branch (lane/kitlegs), not layout noise: the
rung rule's requested-byte-peak-equal condition is not met, and the message differs, so MOVED
is the correct read. (The kit's tree dir was removed, so the exact commit was not bisected.)

## Class
Real A/B difference (requested-byte peak moved), correctly judged MOVED. Not a
verdict-rule defect; the "both refuse, message differs, equal peak" LAYOUT extension is not
warranted here (peaks are unequal) and would be a new rule on speculation.

## Fix
None. test_verdicts.py unchanged (21/21 ok). git log --since=14.days on tests/core/memgate/
was empty (no prior rule patches). Follow-up for the kit: explain the -66.8 KB peak on this cell.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Report only; scratch under
$PCREC_TMPDIR/scratch/mgaa/ (A1, A2, aa.py, it.py).
OWED: none
