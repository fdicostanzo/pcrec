# Lane mechblind -- blind planted bugs after fixed-place groups moved to the DFA (K291), and four time limits (K292)

## Summary
Three sabotage rows (S4481, S3077, S780) were UNDETECTED because the DFA now finishes their witnesses' searches. Each is mended and DETECTED here.
No blind row hides a wrong answer or a product bug. Four time limits that fired on green code are raised and now report TIMEOUT; the axes limit reaches
2.3x, not 4x (open, below).

## The cause
`-fvm-free-search` (D257) finishes the search of a pattern with fixed-place groups on the DFA. The artifact still stamps `vm` / `hybrid`, so a
witness reading only those stays green. `RX_VM_SEARCH` says who finishes. Confirmed per row by its own plant in a borrowed tree:
- S3077: `([^@ ]+)@x` stamps `REQ_HANDOFF "none"` under the plant by default, `"unbounded"` under `-fno-vm-free-search`.
- S780: by default the plant changes no answer and no compile; under the deny `(\d+)$(?=\n)` and `(\d)$(?!\n)` refuse to compile (K176 guard).
- S4481: established by the brief; the deny cell is red by `src/core/compile.c`'s product guard.

## Census
Read by stamp: every row's `--pattern` and backquoted header patterns compiled, asking `RX_VM_SEARCH`.
- 2749 rows; 223 speak of a hybrid, prefilter or VM search; 242 have a witness stamping `vm` with `VM_SEARCH "dfa"`; union 410.
  (Backquoted header text is not always the witness, so 242 is an over-count.)
- The full cloud mech run at c51bc6c0a (53122420146, unfinished: 65 of 120 shards read) is the measurement. With the 20 suspects run here,
  225 of the 410 have a verdict; blind: exactly S4481, S3077, S780. **185 are not answered yet**: that run answers them; read its verdict.
- Run here (all DETECTED but S3407, UNDETECTED EXPECTED): S1707 S1708 S1710 S1711 S1712 S370 S371 S372 S3405 S3406 S3407 S420 S421 S423 S469
  S529 S6067 S616 S82 S886. The log's summary trailer is broken (I edited the matrix script while it ran); all 20 verdict lines were printed.
- Tests that are not plants: `run_product_emit.sh` HYBRIDS, `run_handoff_reach.sh`, `run_rev_end.sh` §4 and the window twin were read and
  mended. The twin's E-VR check was empty on 79 of 108 hybrids. The other suites that mention a hybrid were NOT surveyed.

## Mended rows
The old witness stays beside a `-fno-vm-free-search` cell that requires `VM_SEARCH "vm"`; each REACH proves that cell.
- S4481: DETECTED, prodemit 2 fail / 35 pass (internal error "the machines hold a checker and the attempt records no lookaround product"). The
  row's original "primed hybrid" assertion sits behind that guard and no plant now reaches it alone.
- S3077: DETECTED, memfnreach 2 fail / 25 pass (`([^@ ]+)@x`, `(\w+)@x`: handoff "unbounded").
- S780: DETECTED, revend 3 fail / 35 pass, revtwin 1 fail (the compile is refused, not the sanitizer).

## Limits
| limit | was | now | slowest measured |
|---|---|---|---|
| subject ceiling and need checks | 1200 s | 3600 s | 763 s (ubsan, cloud) |
| simd floor checker | 2400 s | 10800 s | 2557 s (mech matrix); a 2534 s figure is a CUT run |
| mech arm (`MECH_ARM_WALL`) | 3600 s | 14400 s | 2889 s complete; the clean full-corpus run was CUT at 3600 s (true time unknown) |
| cloud step, `mech` and `mechrows` | 180 min | 340 min | a shard must hold one arm limit |
| cloud step, `axes` | 150 min | 340 min | 8802 s, so 2.3x |

- A fired limit prints `TIMEOUT after N s (not a verdict on the code)`. The gather names a shard whose every FAIL line says so TIMEOUT (still RED).
  The mech matrix scores such a log unmeasured, so a plant cannot be "detected" by a timeout (two new rows in its scoring self-test).
- What sets the job limit: the kinds table's `limit_min` (step), plus 15 for the job; GitHub's job limit is 360.
- Axes, not done: 4x (35,000 s) does not fit a job. Re-sharding 24 to 48 lowers the predicted slowest shard from 5366 to 3584 s (about 3.5x with
  this limit) for about 5.5 more runner-hours a run. 4x needs the unit `--engine -fno-start-set` (2758 s predicted) split. Shard 1, the one
  that timed out, also runs the oracle check, the form census and the floors, which the plan does not weigh.
- A hung suite now holds a cloud shard for up to 340 min.
- The anomalies in the c51bc6c0a run (S3533, S5763, S5670, S5893 `simdfloor` red on the clean tree; S3822 `no-count`) are limit shaped by
  their rows; the simdfloor logs were not read. They are in the named cloud run below.

## r456
Fixes of the review (lane mechblindfix, 2027-01-01).
- F1: `score_arm` reads a command's limit status (124, 123, 122) with no failing line as a timeout, for every arm; `run_window_twin.sh` prints the
  phrase and its sweep's named failures as `FAIL:` lines. Selftest rows fail with the fix taken out (`'11000', not '00100'`, two rows).
- F2: the twin is red unless the E-VR counter went in exactly once where `VM_SEARCH "vm"`. The critic's misspelled replacement: 133 failures; clean 0.
- F3, F5: the gather says TIMEOUT only for limit and make lines with one red section, names two or more, and lists a cut shard's FAIL lines
  (`cloud_gather.test` (14), (15)).
- F4: step limits `test` 240, `ubsan`/`asan` 150 min; `cloud_kinds.test` compares them with the suites' limits.
- F6: a form-census floor on hybrids whose search the VM finishes; `utfcheck` gains config KWV (`-fno-vm-free-search`, 42 such hybrids, floor 38).
- F8, F11: cut figures named; S3077's REACH also shows an admitted handoff; S4481's header names the two flags that would blind it.
- F7 open (K292), F9 not taken, F10 noted.

## For the landing
- No new sabotage rows, no `.rxt` change, nothing under `src/`.
- `tests/mech/run_sabotage_matrix.sh` changed in `score_arm` and `arm_bounded`; `lane/walkerc` and `lane/k287` also touch `tests/mech`.
- `docs/summary/testing.md`: `verified:` bumped (it states no limit).

## STATE AT HANDOFF
After r456 (queue job 500-mechblind-proof, green at ee8cc4dda): `make strict`, plan-lint, doc-lint, spec-history, claudemd-size, ci-shards,
cloud-population, summary drift (testing.md re-read, bumped), `utfcheck` 4/0; rows S4481, S3077, S780 reached and DETECTED.
`cloud_gather.test` 40/0, `cloud_kinds.test` 25/0, `cloud_failures.test` 38/0, sabotage anchors and reach-arm lint green; window twin clean 0
failures, 133 under the critic's mutant; the scoring selftest fails with F1's fix taken out; form census 0 failures (1121 hybrids searched by the VM).
OWED: none
Not waited for: cloud `test` and `mechrows` (S4481 S3077 S780 S3533 S3822 S5763 S5670 S5893) from this branch's final commit, owner mechblind.
