# neonn2fix report

## Summary
N2's open red (check F demanded zen1+zen4 lines for span-vector-q16) is fixed: the official CPU class set is now PER LEVEL from one declared table. test-subst-d27 is red/over-cap identically at the lane tip and at base acc98ced1: pre-existing Mac slowness, not fixed (not this lane's item).

## Changes
Commit cf212cb8f.
- tests/memfn/rows_check.py: `SIMD_LEVEL_CLASSES` (w16, w32 -> zen1, zen4; q16 -> m1max-p). Check F requires, per level a row has lines for, exactly that level's classes (a missing class or a non-official class is a FAIL); a level absent from the table is a FAIL.
- tests/memfn/simd_accept.tsv: header documents m1max-p and the per-level set (D147 add. 8.1); line `span-vector-q16 q16 m1max-p CANDIDATE unofficial`, `-` digests.
- docs/design/memfn/integration.md section R4.9.5 table: q16 row (Mac P-core, E-core runs refused, D147 add. 8.1).

## Gates
- Premise: base `make CC=gcc-16 test-memfn-rows` red on check F naming span-vector-q16 only (264 passed, 1 failed).
- test-memfn-rows after fix: green (265 passed / 0 failed; second section 118 / 0).
- Drills, each red then restored (final run green):
  - q16 line removed: `FAIL: simd_accept.tsv: SIMD row span-vector-q16 lacks a line per level x that level's official classes {}, or has a line for a non-official class (off: [])`
  - q16 removed from the table: `FAIL: simd_accept.tsv: SIMD row span-vector-q16 has level q16, which SIMD_LEVEL_CLASSES does not declare ...`
  - vrun-w32 zen4 line dropped, m1max-p line added: `FAIL: ... SIMD row vrun-w32 lacks a line per level x ... {'w32': ('zen1', 'zen4')} ... (off: [('w32', 'zen4'), ('w32', 'm1max-p')])`
- `make CC=gcc-16 strict`: clean.
- CLAUDE.md untouched (no size check needed).
- test-subst-d27 (Mac lock held; wall includes the build; make's own 3000 s cap fired):
  - tip (cf212cb8f): rc=2, wall 3000 s, `checks passed: 2 / checks failed: 21`, `make: *** [test-subst-d27] Error 1`.
  - base acc98ced1 (git archive, clean build): rc=2, wall 3035 s, same verdict lines (`checks passed: 2 / checks failed: 21`, Error 1).
  - Same failures at both (diff big FAIL=15/15, api TSan, cli with missing log dirs after the cap kill). Pre-existing Mac slowness; nothing to fix here.

## Deviations
None. The `timeout 4000` wrapper never fired: the suite's own 3000 s cap did.

## STATE AT HANDOFF
Rulings file empty (no entries applied). Lane committed; nothing running; Mac suite lock released.
OWED: none
