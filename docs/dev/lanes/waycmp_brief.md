LANE waycmp (sonnet): a test that finds a pattern refused although another form fits
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it, then docs/dev/guide/README.md.
Scope: only /home/pcrec/projects/pcrec (your worktree) and scratch under /var/tmp/pcrec-pcrec/scratch/waycmp/. Worktree: /home/pcrec/projects/pcrec/worktrees/waycmp (branch lane/waycmp, cut from lane/k278, which holds K278's fix). First command there: `git rev-parse --show-toplevel`.

TASK: build the comparison test that review r420 proposes in place of a table: section "What to build in place of unit 1" of /home/pcrec/projects/pcrec/docs/dev/reviews/2026-12-29-r420-waysback-design.md (READ IT WHOLE; findings F2 and F5 too). One section in tests/codegen/run_fallback_table.sh. TIER: sonnet.
INPUTS: the critic's prototypes, /home/pcrec/projects/pcrec/docs/dev/reviews/r420_waysback/mended.py and small.py; the design's sweep, /home/pcrec/projects/pcrec/docs/dev/lanes/tieback_evidence/ways.py (its two gaps are named in F2); worktrees/k278/docs/dev/lanes/k278_report.md; docs/spec/limits.md §8.4 and §8a¶5; tests/CLAUDE.md.

RULINGS ALREADY MADE:
- r420 accepted by main 2026-12-29. No table, no change to src/. The test is the class guard of K278 (D203).
- Red: any default that is refused where one of `-fno-prefilter`, `--engine=vm`, `--unroll=1` fits. ONE exception, worded as the review has it: the smallest form is `--unroll=1` and the run did take `unroll-rescue`. Never "the refusal names the option".
- A default refused for a limit is ASKED, never skipped (that gap hid K179 and K207).
- The patterns are a fixed committed list with a counted floor of limits asked; the four old bugs' patterns (K177, K179, K207 both halves, K278) by name.
- Harness work stays minimal (owner). Parallel over cores with a pool, a serial control, a wall time under about a minute on this box; on the cloud it runs in an existing shard.

BUILD GO: tests only (main; a class guard for a bug, D203). src/, cli/, lib/, memfn/ stay untouched.
IDS: sabotage S5964 to S5966. Needed: one plant that brings K278 back (the test must go red), one in which the default that is refused is skipped. Reuse S5960's plant if it already shows the first; say so instead of a second row.
PREMISE TEST: on lane/k278's build the test finds nothing; on a build of main (957f976d2, which has K278) it finds K278. Show both.
STOP RULE: a cell that is red on lane/k278 and is not one of the review's named exceptions is a FINDING: report it with its pattern, do not add an exception.
ARCHITECTURE NOTE: none: a test.
BOX: R-1 in your rulings file.
OWED RUNS: as your last act send `scripts/cloudrun --owner main --kind test --ref lane/waycmp --name waycmp`, and `--kind mechrows --rows` with your rows; show `git ls-remote origin 'refs/heads/cloud/*/*/waycmp*'`.
DELIVER: docs/dev/lanes/waycmp_report.md (at most 60 lines, plain words), docs/testing.md's line for the section, CLAUDE.md lines where files are added, the shard table regenerated if a row is added. `scripts/lanecheck waycmp`, commit, report in at most 8 lines, end.
