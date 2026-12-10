# s44tri report: cloud mech shard 44 (run 48415078121, sha e03a53951)

## Summary
Shard 44 hit the 180-minute step limit because ONE row, S3789 (core arm,
plant in src/ir/nfa.c), never finished. It is a test-infrastructure defect
(an unbounded checker binary), not a verdict and not evidence of a product
slowdown. Fixed by a wall bound on every checker binary in
tests/core/run_core_tests.sh; shard-44 rows re-dispatched to the cloud.

## Diagnosis
- Job 148704896065 log: the shard ran two rows at a time; every row logged
  `-- running` and S896 (the heaviest) finished in 1086 s per units.tsv. The
  18 other rows are in units.tsv; S3789 is the only row of the 19 with no entry.
- The step's orphan-process list at the timeout names two `product_check`
  processes (a parent piped to tee, and its forked child = decline_row's child,
  tests/core/product_check.c:1778). Only the core arm runs product_check
  (matrix `core)` arm -> run_core_tests.sh); S3789 is the one unfinished core row
  (S3578, S3964, S4424 finished).
- S3789 had never been measured (cloud_mech_shards.tsv: ESTIMATE 95.7 s), so
  this is its first cloud run; the plant leaves N_CHK's index uncounted and
  the forked decline-row child (k >= 22 lookaheads, a 2 GB allocation cap, no
  wall bound) evidently neither refused nor died.
- Class: a checker binary run with no wall bound, under a plant that can make
  it loop (the known gen_run shape). The arm's score would have been DETECTED
  by any bounded failure. Not shown: which loop the child sat in (a local
  repro needs a plant build, held off by the 20:00-01:00 box hold). Not a
  product regression: no clean-tree path runs this plant.
- Sibling sites (D203): run_core_tests.sh ran 8 checker binaries, 7 with no
  bound (only scope_check had one); the matrix's other arms are likewise
  unbounded (about 120 `)` arms in run_sabotage_matrix.sh, only the reach
  command and one make carry a TIMEOUT_BIN) - listed, not changed here.

## Fix
tests/core/run_core_tests.sh: timeout_bin.sh sourced at the top; every
checker binary (BIN, BIN2, BINP, BINX, BINX collide, BIN3, BIN4, BIN5) runs
under `"$TIMEOUT_BIN" 900`. A hang is now rc 124, which every pin check
already scores as a failure (a DETECTED plant, a red clean tree). 900 s is a
guess generous against ~96 s estimates; if a clean tree trips it, measure.

## STATE AT HANDOFF
Committed on lane/s44tri. Cloud mechrows re-run of shard 44's 19 rows on the
branch tip dispatched as the last act (ref in the final reply). OWED: its
verdict; in particular whether S3789 now scores DETECTED, and its measured
weight, then root-cause the loop (open question above) after 01:00 if it
reports a timeout.
