# r291 posmass (code, one critic): the necessary-run walk scans each position set once; liveness in one linear walk

Subject: lane/posmass e53420599, base 263ee2b6f; critic opus, blind to the lane's report, 2026-12-22. **Verdict: land with one listed fix (test only).**

## Findings (the critic's text)

# r291 posmass code check, findings

Started.
Held so far: 300,000 random machines (loops, chains counted and unbounded, dead ends, several accepts, end/eol views, n 0 to 299) through old and new kn_liveness under ASan+UBSan: 0 differences.
Held: planted rows S4889 S4890 S4891 S4892 S4893 S3713 S3715, each anchor unique (count 1), each turns its named witness red and moves nothing else; BASE is red on all three new WALKWORK rows (no record) .
Note: two exit-status "differences" in the corpus log ((?<=(?>a*))x, (?P=1)) are my perf wrapper misreporting; rerun direct: 1/1/1.

## Findings

F1 CONFIRMED, severity check. The rewritten content row (`rn_content`, src/facts/req.c) has no witness for its ORDER.
- Command: t/mut.py and t/m4.py (private copy `mut`). Planted: cube order dropped (M4), stop after the first position (M6), sign flipped (M7), row removed (M8).
- Expected: some witness red. Observed: for M4 and M6, the three new WALKWORK rows, `ze.th`, the 60 kitproof verdict rows and the 116 `p` facts rows are all unchanged. M7 and M8 were run only on hand tie patterns. Whole suites were not run.
- Reach: over the 6,264 corpus patterns at default, --engine=vm and --engine=dfa, two runs with differing sets reach this row 0 times; 57 times (35 patterns) under -e utf8. S4890 checks its cost only.
- Witness: `.*87.*78` states run 3738 on BASE and NEW; M4, M7 and M8 state 3837. M6 needs a pattern whose runs share a first position and is not separated by it.
- Not a defect in the new code: old and new agree everywhere measured. The gap predates the lane, but the lane rewrote the function.
- Proposed: before landing, add the `p` row `.*87.*78` req_whole_run 3738 to tests/codegen/run_facts_checks.sh and one sabotage row (M4).

No finding of severity answer, output, speed or doc.

## What held

1. Same output.
- Old necessary-run code: each comparison recomputed every position's information, the mass of the least-mass position, and both cubes before comparing sets. New: the first two are read from a per-walk table keyed by set address, the minimum is taken directly, and equal sets are skipped before their cubes.
- Key: read every producer (rb_pos_set, rb_ctx_item, pd_byte_join, rn_meet_pos). Each fills an arena set before putting it in a run and never writes it after; the table is new per walk; no scope release inside the walk. Every table hit was recomputed in the dual build: 0 stale.
- Ties: only the mass VALUE is read, so which least-mass position wins cannot matter. Empty run: 0 on both.
- Old liveness: for each popped state, scan all states for an edge to it. New: the same edges listed backward once. The result is a set, so visiting order cannot reach the output. Only caller is cc_anchored, on the forward anchored machine; the reverse machine never gets here.
2. Dual build, abort on difference, output also compared with BASE (stdout, stderr, exit status).
- Corpus 6,264 patterns x 4 modes and 4,000 generated x 4 modes: 0 real differences, 0 aborts, 0 timeouts. 55 corpus rows were flagged by the sweep; all were exit status misreported by my perf wrapper, and all 55 agree when run directly.
- Reach, corpus default: 1,451,059 table hits, 17,359 scans, 23 growths (8 patterns); liveness on 2,693 patterns. Generated default: 35.9M hits, 158 growths, liveness on 3,127 (1,253 with counted chains). Liveness is never reached under --engine=vm.
- 300,000 random machines under ASan/UBSan: 0 differences.
- Not covered: `--source` composition, --emit-facts, --emit-ir.
3. Cost.
- Bounds: run comparison, at most 64 table reads a side, 4 comparisons a concatenation, plus one scan per distinct set. Liveness: states x classes to list edges, then each edge once.
- 16 shapes at n, 2n, 4n, default and vm (tmp/cost.log): output same on all 96 cells; scans never exceed positions; liveness steps x2.0. Largest gain a x 8192 under vm, 10,154M to 387M. Peak memory within 1 MB of BASE everywhere.
- Corpus instruction sum: 0.978 default, 0.942 vm, 0.977 dfa, 0.916 utf8. Worst ratios are about 1.012, on compiles of about 0.44M instructions (a few thousand instructions).
4. Checks. S4889 to S4893, S3713, S3715: anchors unique; each planted in a copy turns its named witness red. S3713 and S3715 plant the same defect as before (only the added argument changed). BASE is red on the three WALKWORK rows only because it prints no record; S4889 and S4891 are the real old-cost controls.
- A table growth that forgets its rows (M3) passes all witnesses: it costs x1.5 scans at most here and changes no answer. No action.

VERDICT: land with listed fixes (F1).

## Rulings (main, 2026-12-22)

- **F1: FIX-NOW,** test only: the facts row `.*87.*78` with `req_whole_run` 3738, under utf8 as well as by default if both reach the order, and sabotage row S4917 that drops the cube order. Made by main on the branch once the lane's queued jobs have ended (they read its worktree); no new cloud run for it.
- Not covered by the critic (`--source`, `--emit-facts`, `--emit-ir`): the full suites cover the first two; the corpus comparison job of the lane covers the artifacts. No further round.
- LANDS when F1 is in, the lane's six queue jobs and its cloud test and recidentity runs are green.
