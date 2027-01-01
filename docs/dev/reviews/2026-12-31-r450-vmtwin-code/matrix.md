# Findings: matrix

# lens matrix (sonnet). Refs: subject 46d87aa34; M = tests/mech/run_sabotage_matrix.sh

## OVERRUN (disclosure)
My first clean-run batch split jobs with an IFS=tab `read`, which drops the empty flags field, so three jobs (t00-t02) ran the
WHOLE tree directory for ~495 s each (about 25 min of harness running). That broke the 20-minute cap and the no-whole-corpus rule.
Those three outputs (matrix/clean.t0*.log) are INVALID and unused. I ran no harness after that.

## Findings

matrix-1 CONFIRMED (design; promise 5, and 4). M harness arm: two runs are never needed; ONE run with RXTVM=1 gives the same
verdicts. run.sh with RXTVM=1 already answers every ordinary case AND the re-run, and counts both in `cases failed`. The loop
instead repeats all ordinary cases on every row green in run 0, and on every clean-tree key. Of 496 harness rows, 213 name a target
with ZERO re-run blocks on the unplanted compiler (table below; lookbehind_variable_witness 27, altnf_rules 12, reqcube 11,
refempty 10, ...), so run 1 repeats run 0 exactly unless the plant moves engine choice. 117 of the 213 are multi-suite rows (harness
often green there); their table weight (all suites of the row) is 12,485 s of 350,535 s, an upper bound, not the harness share.
Single run costs one VM re-run extra on rows red by default (estimate from compile counts only, not timed: 687 re-run + 601 hybrid
compiles over 8,960 = ~14%); it saves a whole ordinary run on each green row. It wins when >~12% of rows are green in run 0.
Fix: replace the loop by one invocation with RXTVM=1. It also removes matrix-2, -3 and -4. Effort: ~10 lines.

matrix-2 CONFIRMED by stub (answer of the matrix; promise 4 "stops saying DETECTED"). Plant red in run 0, clean run 0 green, clean
run 1 timed out / no summary / no case: verdict ANOMALY `(clean-tree:no-count)`, although the plant was caught by a run whose clean
twin passed. The plant side ran one run, the clean side two (M harness arm `[ "$f" = 0 ] || break`, score_arm CLEAN_RUN branch).
Command: matrix/scen.sh R G G T (and R G G Z) over funcs.sh cut from the script by matrix/drive.py. Fix: matrix-1.

matrix-3 SUSPECTED (check; promise 4). CLEAN_WAIT = MECH_ARM_WALL+600 = 4200 s (M, beside ARMT), but the clean harness run is now
two invocations, each allowed 3600 s. A row waiting on another row's whole-corpus clean run gives up at 4200 s -> ANOMALY
`waited-..s-for-pid`. 66 rows have the whole corpus as target; their largest weight is 1,921 s, so two runs can reach ~3,800 s.
Confirm: the `clean-tree run: arm-harness-* N s` line of a matrix run. Fix: matrix-1 (or 2*wall+600).

matrix-4 CONFIRMED by stub (niche; promises 4). Clean and plant compare DIFFERENT runs. (a) plant G,V / clean R: clean log is run 0
only, plant log is run 1, so a VM failure that exists on the clean tree too is read `new` = false DETECTED (needs the plant to cure
the clean red). (b) plant red at a.rxt:10 under run 0 only, clean red at the same line only under the VM (key has no engine tag):
`base` = lost DETECTED (scen.sh V G G V -> UNDETECTED). (c) any standing clean red in run 0 turns the VM re-run off for that target
on both sides (scen.sh R G R G). None is live: clean targets are green today. Fix: matrix-1.

matrix-5 CONFIRMED (check; promises 3, 4). NOTHING tests the matrix arm's second run. `grep -rln RXTVM tests scripts Makefile`: only
run.sh, run_size_log.sh, vm_rerun_check.sh, Makefile, S6065, two CLAUDE.md and M itself; S6060-S6067 are all `vmrerun`
(harness/Makefile rows); M's _clean_arm_selftest stubs run_arm. Deleting `RXTVM="$vm"` or the loop (the natural mis-merge, below)
turns nothing red. Fix: one stub-tree case in the script's self-test that drives the real harness arm and checks the run.sh stub saw
RXTVM=1 (and, with it, a plant seen only there reads DETECTED). ~15 lines.

matrix-6 SUSPECTED (check; promise 4). Rows declared SAB_EXPECT=UNDETECTED on the harness arm were not re-declared. Targets with
re-run blocks (unplanted): S-U9 tests/utf8 13, S160 tests/recursion 144, S178 tests/atomic_groups 1, S3407 spanarms.rxt 2 (+2
hybrid, and the -fprefilter run carries DFA code), S602 possessify.rxt 33. Any of them may now be DETECTED, which the matrix reports
as UNEXPECTED (red). S153 (inlookaround.rxt, 0 re-run blocks) cannot unless the plant moves engine choice. NOT run (cap). Confirm:
a mechrows run of S-U9 S160 S178 S3407 S602 before landing.

matrix-7 (doc/check, minor; landing). tests/ci/cloud_mech_shards.tsv and measured_mech.tsv weigh harness rows as ONE run. No hard
limit is near: mech per-shard limit 180 min vs predicted 2,931 s; test-corpus 682.8 s alone in its shard vs 50 min; test-rxtsource
87 s + vm_rerun_check (48 s here) vs 50 min; ci.yml's 30 min covers only make + strict. Only CLEAN_WAIT (matrix-3) is close.

## LANDING: union with lane/mechtrim (4ecbacc92)
Keep BOTH: mechtrim's `for t in $SAB_HARNESS_TARGET` list (already auto-merged above the conflict) and its no-case guard, INSIDE
whatever runs. Literal union of the conflict (comment = the vmtwin side's):

                local vm
                for vm in 0 1; do
                    PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" RXTVM="$vm" \
                        RXTFLAGS="${SAB_HARNESS_RXTFLAGS:-${RXTFLAGS:-}}" \
                        "${ARMT[@]}" bash "$tree/tests/harness/run.sh" "${target_arg[@]}" \
                        > "$work/harness.log" 2>&1
                    p="$(grep -m1 '^cases passed:' "$work/harness.log" | grep -oE '[0-9]+')"
                    f="$(grep -m1 '^cases failed:' "$work/harness.log" | grep -oE '[0-9]+')"
                    [ "${p:-0}" != 0 ] || [ "${f:-0}" != 0 ] || f=""    # no case ran: unmeasured
                    [ "$f" = 0 ] || break
                done
                score_arm ...

With matrix-1 (preferred): the same body once, RXTVM=1, no loop, no break.
Careless resolutions:
- take mechtrim's side: the VM re-run leaves the matrix SILENTLY (matrix-5): VM plants on DFA-taken patterns read UNDETECTED.
- take vmtwin's side: loses the no-case guard. Verdict mostly survives (run.sh exits 1 on no case -> `stopped-rc1`, scen.sh Z G),
  only the cell changes (0fail/0pass(stopped-rc1) instead of ERR).
- keep both texts one after the other: 3 harness runs per green row; the guard's f is overwritten by the loop.
- guard after `done`: same verdicts, one wasted second run when run 0 ran no case.
Shard table: GENERATED, do not hand-merge. Take either side, then `make cloud-reweight KIND=mech` on the merged tree, then
`bash tests/ci/cloud_mech_check.sh tests/ci/cloud_mech_shards.tsv` (every sabotage id exactly once). Taking mechtrim's side without
regenerating drops S6060-S6067 and that check goes red. mechtrim adds no rows (its diff: Makefile + M). Weights only learn the
second run after a measured run (`MEASURE=1`).

## PROBED-AND-HELD
- Clean tree, RXTVM=1, the two (target, flags) pairs with flags (5 rows): multiline.rxt -fno-one-pass-caret 3361 pass 0 fail (6 re-run
  + 6 hybrid); lookbehind_variable_witness.rxt -fno-long-lookaround-dfa 54 pass 0 fail (re-run blocks=0: pure repetition).
- The 15 most-used single-file targets were NOT run individually (cap). Argument only: with default flags each is a subset of what
  `make test-corpus` runs with RXTVM=1, so a clean red there would already fail the gate. Not checked: a file run alone vs in the
  whole corpus (122 distinct single-file targets, 379 rows).
- Stub matrix, 16 combinations (matrix/scen.sh): G,G/G,G UNDETECTED; R/G,G and G,V/G,G DETECTED; plant timeout in run 0 or run 1
  ANOMALY NO-LOG; plant no-case ANOMALY stopped-rc1 (conservative, plant's work). arm_rc accumulating over two runs gave no wrong
  verdict. clean_key needs no RXTVM (both runs under one key). NOCOMPILE_ERE reads the last run's logs; held while clean is green.
- Parallelism: the re-run is inside flush_block, so inside the per-file worker pool. By block count no file dominates (top:
  revend/stage2_captures.rxt 67 of 687, recursion/d27/sr_spellings 39, lookaround/d27/matrix 36). Wall per file NOT timed.
- Population reader: `build/pcrec --list-source` + one compile per block (matrix/sweep.py): 9,626 blocks listed, 666 refused, 8,960
  artifacts (harness logs 8,979): 687 re-run, 601 hybrid, 3,183 on VM, 5,090 DFA without groups.
- CHECK-19 audits, read-only on the subject tree: check_matrix_arm_bounds (140 commands, 0 unbounded), check_sab_after_idents,
  check_sab_reach_arms green; cloud_san_check (55 scripts) and cloud_mech_check (2,669 ids) PASS. No new section, so TEST_SECTIONS /
  .PHONY unchanged. vm_rerun_check.sh is not a run_*.sh, so the TT-9 manifest audit does not see it (no failure, no sanitizer run
  of it). check_shards.sh not run with its section list (my call without it refused: "ZERO section names").

## End
CRITIC COMPLETE
