# Lane vlbfix5 report (2026-12-02)

Branch `lane/vlbfix5`, cut from lane/vlbfix4 40b829308. Code sha for every gate and cloud run: 97bc6ece1.
No file under `src/`, `cli/` or `lib/` changed: no emitted byte moved, no abi or identity sweep is owed.

## STATE AT HANDOFF

- OWED: none (the deliver file declares none). The box batch and the two cloud runs below are queued, not waited on.
- Rulings: `vlbfix5_rulings.md` was empty at every checkpoint. Last entry applied: none.
- Commits: 97bc6ece1 (rows, witnesses, gate, shard table), then this report.
- The worktree is new: no earlier lane's queued jobs to cancel.
- Allowlist rule: no allowlist or exception row was added (none of the fixes needed one).
- New sabotage id: S3780 (the brief's range starts there). Main records it in `worktrees/.mgr/sabotage_ids.txt`; next free S3781.

## ROWS

Plant evidence below is from `tools/review/plant.sh` on this tree (built clean at 40b829308, then at 97bc6ece1 for the edited rows),
each witness compiled by the clean `build/pcrec` and by the planted compiler. Scratch:
`/var/tmp/pcrec-pcrec/scratch/vlbfix5/` (`single.sh` reproduces the gate 10(a) and reject-row figures).

1. **S1969-lb-ceiling-off-by-one: UNDETECTED (cloud shard 67). Cause: stage 2 made the ceiling TWO sites.**
   - The judging walk's running sum (`lj_check`, `f->sum > LA_LOOKBEHIND_BRANCH_MAX`) stops the walk at 65536. Then
     `la_widths` (the planted line) is asked for the reason.
   - So the plant no longer flips acceptance. `(?<=a{65535}b)x` stays refused, but with
     `internal error: a lookbehind's walk stopped with no rule to report (pattern offset 0)` instead of the ceiling sentence.
     The W9b `perr` cell in `lookbehind_variable_witness.rxt` reads that as a pass (`corpus:0fail/54pass`).
   - The planted line is still the live decision of the SENTENCE. Fix: the witness moves to the reject table, which checks the
     sentence. New gated row `(?<=a{65535}b)x` -> "... (this one has 65536) (pattern offset 0)". `SAB_SUITES` is now
     `harness reject`. The row's text says why.
   - Plant evidence: the new reject row PASSES on the clean compiler and FAILS on the S1969 plant (the internal error).
2. **S3780-lb-walk-ceiling-off-by-one: NEW, the ceiling's other site.**
   - A plant of the walk's stop alone (`> LA_LOOKBEHIND_BRANCH_MAX + 1`) is invisible at `(?<=a{65535}b)x`: the full walk ends
     and `la_widths` refuses with the same sentence.
   - It IS visible where something follows the boundary inside the lookbehind: `(?<=a{65535}b(?<=c+))x` is refused for the
     inner's unbounded length @13 instead of the outer's ceiling @0. That is the existing "item-local ceiling" row
     (`(?<=a{60000}b{6000}(?<=c+))x`, 66000) at the exact boundary, which nothing pinned.
   - New gated reject row `(?<=a{65535}b(?<=c+))x` -> "... (this one has 65536) (pattern offset 0)": PASS on clean, FAIL on the
     walk plant (`... bounded length (this one is unbounded) (pattern offset 13)`), FAIL on the S1969 plant too.
   - The reject guard moves gated 155 -> 157 (both rows), with its reason prepended to the guard's message.
3. **S3707-lb-met-not-judged-itself: ANOMALY BUILD-FAILED (cloud shard 61; vlbfix2 and vlbfix4).**
   - Cause: the anchor still matched, the AFTER text did not compile. vlbfix2 (ef797d927) deleted the walk's `zero` flag, so
     `lj_push_alt` lost its fourth argument; the plant still passed `true`.
   - Fix: the AFTER text pushes the body as an item-less ALT (`lj_push_alt(j, it->l, blame)`). With no item the body adds no width
     to the outer's sum, which is what `zero` gave the walk; its references and faults are charged to the outer. The same
     defect, re-anchored faithfully. "(ceiling-free)" is dropped from SAB_DESC: there is no ceiling-free mode any more, the
     inner sequences keep their own local check.
   - Plant evidence (the row's own SAB_REACH witnesses): `(a(?<=b(?<=\1)))x` clean @7, planted @2;
     `(?<=\1b+)(c(?<=\1))x` clean re-entry @11, planted "unbounded" @0. Both move off gate 7's pinned rows (@7, @11). Plant
     compiles warning-free.
4. **S1455-lookbehind-recursion-follows-lookaround: ANOMALY BUILD-FAILED (cloud shard 87; vlbfix2).**
   - Same cause and fix as S3707 (its AFTER text also passed `true`).
   - Plant evidence: `(a(?<=b(?=\1)))x` compiles clean, planted refused re-entry @2;
     `(?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y` compiles clean, planted internal error @19. These are the row's recorded SV8 figures.
5. **Shard 66: the runner was LOST, not a row verdict.**
   - The job log is a 404 because the shard never finished. The check-run annotation reads "The hosted runner lost
     communication with the server ... starves it for CPU/Memory". The "Run the shard" step stayed `in_progress` from 01:51 to
     02:56 UTC.
   - Shard 66 holds S3711-lb-clean-test-removed (the CLEAN test removed: the walk goes exponential). Gate 10(a) in
     `run_lookaround_diff.sh` bounded that compile with a bare 60 s `$TIMEOUT_BIN` only, and the walk pushes its frames into the
     arena: the plant is a RUNAWAY ALLOCATION. Measured with `scripts/watchdog` on the S3711-planted compiler: 3.2 GB RSS at
     5 s, 6.4 GB at 10 s (about 640 MB/s). In 60 s that is tens of GB, past a hosted runner's memory (and past this box's 29 GB).
     The clean compile is 0.07 s and 50 MB.
   - Fix (a check change, learnings §3 read): gate 10(a) compiles through `pcrec_run --hostile` (tests/lib/gen_timeout.sh, K37's
     runaway-allocation path: watchdog wall + tree RSS + CPU, `PCRECRUNMEM` default 512m). That is the house mechanism for a
     compiler that can allocate without bound, and unlike `ulimit -v` it is safe under the ASan axis (the script is in
     `tests/lib/san_scripts.txt`).
   - Evidence (`single.sh`): clean, rc=0 in 0.36 s, `rx_VALID_LB 0`; S3711 plant, killed by watchdog at the 512m cap
     (peak 681 MB) after 1.46 s, rc=122, so the gate still reads red. Its row text records the change.
   - Not measured here: the clean compile's RSS under the ASan-built compiler (expected well under 512m: 50 MB plain).
   - The other 15 shard-66 rows have no lookbehind change. They are re-run on the box (job `mech66` below).
6. **S160-revdet-reverses-call and S903-cmp13-align-raw-from: read NOW DETECTED in vlbfix2's run 46935469692.**
   - S160 (shard 84): `corpus:1fail/2128pass` over `tests/recursion`. That is the same one-case base-tree red vlbfix4 found
     for S151/S152 (the stale perr at `inlookaround_self.rxt:50`, fixed since vlbfix3), not detection.
   - S903 (shard 63): `compound:2fail`. Not a harness arm, so the base-tree red does not explain it by itself.
   - Neither row was flipped. Plant measurement by hand needs whole-tree builds (S903's detector links the tree's
     `libpcrec.a`); both rows are in the box mech job, with CLEAN-tree baselines queued before it (`compound` =
     `make test-compound`, `recharn` = the harness over `tests/recursion`). Reading: baseline green + mech UNDETECTED = no
     change; baseline red = the base tree again (vlbfix4's finding); baseline green + NOW DETECTED = flip with that reason.
   - vlbfix4's own run 46986844589 did not flag either row (it flagged only shards 61, 66, 67, 87).
7. **S151/S152/S219:** shown clean by vlbfix4 on this tree; not re-touched.

Also in 97bc6ece1: `tests/ci/cloud_mech_shards.tsv` regenerated for the new row
(`cloud_units_plan.py mech --measured tests/ci/measured_mech.tsv --slots 30 --waves 3 --write`, the generator's own header form).
`python3 scripts/m6read_check_sab_anchors.py`: 1464 rows, 1528 anchor sites, all resolve.
`VALIDATE_ONLY=1 run_sabotage_matrix.sh` on the seven rows: 7 definitions valid.

## GATES

Box batch `b202612022222431956369`, owner vlbfix5, prio 300, in the worktree. Each job waits for the one before it to go green:

1. `300-…build`: `make -j16`
2. `301-…strict`: `make strict`
3. `302-…reject`: `bash tests/reject/run_reject_tests.sh` (clean tree: the two new rows and the 157 pin)
4. `303-…lookdiff`: `bash tests/lookaround/run_lookaround_diff.sh` (clean tree: gate 10(a) under `pcrec_run`)
5. `304-…compound`: `make test-compound` (S903's clean baseline)
6. `305-…recharn`: `bash tests/harness/run.sh tests/recursion` (S160's clean baseline)
7. `306-…mech`: `run_sabotage_matrix.sh S1969 S3780 S3707 S1455 S3711 S160 S903`. Expected: S1969, S3780, S3707, S1455,
   S3711 DETECTED; S160, S903 UNDETECTED (their rows say so). A NOW DETECTED here reads with item 6's rule.
8. `307-…mech66`: the other 15 shard-66 rows (`S111 S1122 S1189 S135 S1375 S1417 S156 S171 S1908 S3112 S3407 S441 S459 S463
   S634`). If job 7 reads red on S160/S903 this job is cancelled by the chain; `scripts/boxqueue retry` it.

Lane-run, each as stated: the anchor check and the field validation (above); `bash -n` on both edited scripts; the plant
figures in ROWS (single compiles, `single.sh`). The suites themselves were NOT run by the lane: the box was held by vlbfix4's
`make test` throughout, and they are the queued jobs.

## CLOUD RUNS

Dispatched with `scripts/cloudrun --owner main --kind {mech,test} --name vlbfix5-97bc6ec --ref 97bc6ece117eef6a0ddd97d5083229aab402ab48`:

```
97bc6ece117eef6a0ddd97d5083229aab402ab48	refs/heads/cloud/main/mech/vlbfix5-97bc6ec
97bc6ece117eef6a0ddd97d5083229aab402ab48	refs/heads/cloud/main/test/vlbfix5-97bc6ec
```

Expected: the four shards red in 46986844589 now green (shard numbers moved with the regenerated table). The `test` kind
reads the pre-existing tag floor `no-callout 44 < 45` red if it still stands on main (vlbfix4's item 6). The verdicts reach
main as CLOUD-DONE. Nothing here waits for them.
