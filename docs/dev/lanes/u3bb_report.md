# u3bb report: U3 step 3d-B built (primed reseed admitted by `s0-fresh`, under the lever only)

## Summary
Lane u3bb (opus), 2026-12-10, branch lane/u3bb from main edac5b629, worktree `worktrees/u3bb`. Brief: build 3d-B per `docs/design/checkers.md` REVISION 12.4's BUILD PLAN (units B-1..B-8, checks C-B1..C-B4), owner ruling "build-3db: yes build", review r207's rulings applied (`pinned-reach`: construct a primed `run-pinned[-bounded]` witness or decline the branch). 3d-D: nothing built.

- B-1..B-7 are built, one commit per unit (B-5 has a second commit for an anchor fix). B-8 is queued for after 01:00 (a timing run).
- Default streams: 0 diff at every unit (sweeps below). Lever streams: 0 diff through B-6. B-7's lever mover list is in "Sweeps" (C-B3).
- `pinned-reach`: CONSTRUCTED. No corpus artifact reaches the primed `run-pinned[-bounded]` branch, but synthetic ones do: 26 primed, `s0-fresh` HOLDS lever artifacts select `run-pinned` or `run-pinned-bounded` (`u3bb_evidence/pinreach_primed.tsv`). They reach it through the PARKED alternative with C-pin (the kit's `c_pin` sets RE-SEED on a PARKED plan), not the window's RESEED alternative, which WINDOW_RESEED still declines. S-NEW-13 is row S4486, witnessed by `(?<=xy)x(?!ab)ac` (`run-pinned`) and `(?<=xy)x(?!ab)a[bc]` (`run-pinned-bounded`) in the new `tests/lookaround/product_reseed.rxt`.
- Sabotage ids used: S4480, S4481, S4482 (a generated plant id, no file), S4483-S4488. Retired: S4254 (file) and S4416 (generated plant).
- Two findings from my own units, fixed in B-7: (1) B-2 moved the text S468 anchors on, and I did not run the anchor tripwire at B-2; `m6read_check_sab_anchors.py` caught it at B-7 and S468 is re-anchored. (2) B-4 and B-5 each broke `tests/core/start_readers_check.py` (B-4: `dfa_form_derive` stopped reading `s1u` directly; B-5: the new `pcrec_dfa_s0_fresh` reads `s0`) and I did not run it until B-7; the census rows are fixed in B-7.

## Units
| unit | commit | what | gate |
|---|---|---|---|
| B-1 (R-1) | 2a377f2e8 | `pcrec_dfa_reseed_writes` (= `pcrec_dfa_needs_seed`), read by the four reseed sites; S186 re-anchored | sweep `sw/B1`: default 0 movers on every stream (rc 0); lever 0 movers |
| B-2 (R-4) | 62f4dc81f | one start-cell helper (`seed_cell_expr`, `seed_cell_at`, `seed_prime_call`) for the entry initializer and the restart | covered by the B-4 sweep (cumulative from base, 0 movers). Not swept on its own |
| B-3 (R-3) | 5902a6bbc | `acc_emit_top_at`, the loop-top accept statement through one indent-parameterized helper, used by the loop top and the edge path's replay | as B-2 |
| B-4 (C-B2) | 6b33d4f68 | the agreement check walks `pcrec_dfa_seed_of` for every column row, plus `s1g` | sweep `sw/B4`: default and lever 0 movers (rc 0) |
| B-5 (R-2) | 5ee0f7357, bdee91fc5 | the fact `s0-fresh` (`pcrec_dfa_s0_fresh`, at `pcrec_build_min_dfa` after the last minimization, charged, traced `s0_fresh=0\|1`); product_check's independent letter and F-4's four fact-FAILS cases; S4480 | corpus agreement gate (below); product_check 894/91 (collide 870/91); no emitted byte (sweep `sw/B6`, cumulative) |
| B-6 (C-B1) | 3b41e888e | scope assertion in `dfa_form_derive`: internal error on `pcrec_dfa_primed(d) && cand_finish_of(cx) == CAND_ROUTE_VM`; S4481 | sweep `sw/B6`: default rc 0, lever rc 0, 0 movers on every stream |
| B-7 | d6e36c964 | 3d-B proper (below) | sweep `sw/B7` (C-B3), census C-B4, product-emit green, start_readers green, anchor tripwire green, `make test` OWED |
| B-8 | (queued) | counter run on the six FASTER cell-regimes | OWED: queue job `400-main-u3bb-b8`, not before 2026-12-11T01:00 |

B-7 contents:
- The decline split. RESEED declines on the new `DFACT_S0_STALE` (primed AND NOT `s0-fresh`). Its witness column is F-3/F-4's three fact-FAILS rows. HAT_RESEED is new (`DFACT_PRIMED`; the DFA hat's two rows; witness `(?<!bc)\bXYZ(?:bcXYZ)*d`, fact FAILS). WINDOW_RESEED is now a `cost` row. `table-reseed-decline` now reads: a re-seeding NEXT row carries RESEED or HAT_RESEED, and only such a row does.
- `pcrec_dfa_reseed_writes` = `needs_seed` OR (primed AND RESEED does not decline).
- The primed reseed goes through `seed_cell_at`. After it, the loop-top accept statement is replayed (`acc_emit_top_at`), emitted only where a column cell the reseed can write accepts (`reseed_cell_accepts`). Only `scalar-plain` has a top statement.
- `req_k_reentry_sound(d, k)` = K >= 0 OR primed.
- `pf_emit_handoff`: the internal error now fires only on an unprimed machine. The emitted comment has one sentence per sign of K (the D-16 sentence at K < 0). Also updated: `emit_req_landmark_move`'s header, and the comment on `rb_top_back_displaces` (src/facts/req.c), which stays conservative and names its trigger.
- Spec: `docs/spec/tuning.md` §2.41¶8a gains the lever's primed exception. The lever is test-only, so no default artifact moves.

## Checks and plants
- B-5 corpus agreement gate (`u3bb_evidence/fresh_gate.py`, `b5_fresh_gate.*`): `== fresh_gate: 208 rows, 0 BAD`.
  - On 204 primed lever corpus artifacts, the build's trace equals product_check's independent walk and the census reading. One more artifact libpcre2 cannot compile; product_check skips it, and its build fact agrees with the census.
  - F-4's four fact-FAILS cases read FALSE on both.
  - First run: 9 BAD, all from the gate itself. It passed non-UTF-8 argv bytes through `bash -c` (refused by the uutils `timeout`) and did not map the census's `HOLDS` to `1`. Fixed in the gate. No fact disagreed.
- C-B1 (B-6) control: a scratch plant that lowers a hybrid from the PRODUCT NFA (`exact_lo` forced to product) fails the compile of `((?<=xyz)a+xyz)` (lever VM hybrid, K -3) with the new internal error. Row S4481 (that plant) measured DETECTED: `reach:ok(2/2), prodemit:6fail/30pass` (`u3bb_evidence/mech_S4481.txt`).
  - DEVIATION from the plan: the plan asks for a two-edit row (the plant plus the assertion deleted, detected by "the witness's compile exits 0"). No suite reds on a compile that succeeds, so I built the one-edit row: it is the red-on-defect control as a mech row.
  - With the assertion ALSO deleted (scratch `plantD`), the primed hybrid is still refused at K < 0, by another internal error ("a prefilter keeps a re-entry site at a negative K", the hybrid site).
- C-B2 (B-4, row S4488 at B-7) control:
  - Plant: drop the column rows' `seedtgt` marking in scanedge.c `in_degrees`. With the WIDENED loop, the compile of `(?<=abc)(?<!xabc)y*` fails: "state 3 carries a scan edge and is named by seed family seed[0] (column row 2), on a machine whose 'handoff' prefilter reseeds".
  - Same plant with the OLD `s1u`/`s1g`-only loop (scratch `plantE`): compiles, rc 0. So the widening is what reaches.
  - S4488 is the mech row (OWED in the mech job).
- C-B3: see Sweeps (148 equal, plus 5 new-corpus patterns and 3 new witnesses).
- Lookaround gate under the lever (queue job `310-main-u3bb-lookdiff`, B-7 tree; `LOOK_FLAGS=--harness=product PCREC=build/pcrec-harness bash tests/lookaround/run_lookaround_diff.sh`): GREEN, `checks passed: 13`, `checks failed: 0`, 0 disagreements with libpcre2 10.46. (Its lock.log carries `rm: Permission denied` lines on `scratch/crit-vlookbehind/`, another session's files. That is the queue's cleanup, not this job.)
- Corpus pins: `scripts/regen_pins.py` for the new `.rxt` (commit 617aa98dd), `lost=0, problems=0`. rxtsource counts, the s2 vm-forced manifest (+5 rows) and the D3 census (+1 member, `(?<=xy)xy/users\d+`, in byte/utf8 c-vm).
- C-B4 (no `vm` artifact's NEXT/engine moves): census rerun with the build as the third arm; see Sweeps.
  - Control: `plantD` (primed hybrid, assertion removed) refuses the hybrid witness, so a `vm` artifact moves to ERR there (shown on the witness; not run over the corpus).
- Generated decline plants (`run_product_emit.sh --plant`):
  - S4415 (RESEED emptied): RED on answers, `(?<=zq)(?<!bzq)X(?:bzqX)*c` from 0 got `-`, libpcre2 3,9.
  - S4482 (HAT_RESEED emptied): RED, but as a GENERATED-CODE COMPILE failure. The hat's one-byte `rx_forward_seed_state` is not emitted on a primed machine. It is reached: the planted stamp is `first-memchr-bounded`. This matches the precedent of window-reseed's and pinned's compile reds.
  - `--plant-check`: 8 plants, 8 edits, 0 bad.
  - The generator's fact-set regex did not take digits (`DFACT_S0_STALE`). It answered "no plant S4415" (loud) and is fixed.
- product-emit (`run_product_emit.sh`, at B-7): every section PASS. Decline: 12 witnesses answer libpcre2's; the tie has 10 sites. The new `product_reseed.rxt` passes 38/38 under the levers, and every block reaches the primed reseed text.
- New mech rows (all field-validated; measured in the OWED mech job):
  - S4483 (S-NEW-6, one-byte row)
  - S4484 (S-NEW-11, replay dropped)
  - S4485 (S-NEW-11b, plain re-test on every form)
  - S4486 (S-NEW-13, `pf_emit_ofs_land` on `needs_seed`)
  - S4487 (S-NEW-12, `scan_state_written` on `needs_seed`)
  - S4488 (C-B2)
- Re-aimed or re-anchored rows:
  - S4253: at c1, reach on `byte-class` plus primed.
  - S3884: on the composite bit.
  - S3405: S-NEW-7, anchor `req_k_reentry_sound(s->d, k)`.
  - S468: moved by B-2.
- Retired: S4254 and S4416. Both answered right after 3d-B, because their witness is fact-HOLDS and WINDOW_RESEED is a `cost` row.
- Measured earlier: S4480 (S-NEW-10, B-5) DETECTED (`core:4fail/24pass`; reach pop 1).
- product_check: default 894 passed / 91 notes, collide 870/91, rc 0 at B-7. The RESEED letter is now `s`: primed AND NOT the independent `s0-fresh` walk per forward machine, with the reverse machine read as not fresh. HAT_RESEED's row is `p`.
- Tripwires at B-7, all green:
  - `start_readers_check.py`
  - `m6read_check_sab_anchors.py` (1707 rows)
  - `check_sab_reach_arms.py`
  - `check_sab_after_idents.py`
  - `make strict`
  - CLAUDE.md sizes
  - `tests/axes/run_axes.sh` on the new `.rxt`: 0 UNDOCUMENTED refusal (only the expected subset floor lines)
- REACH_ONLY matrix: not run separately. The OWED mech job runs the changed rows with their reach.

## Sweeps
- B-1, B-4 (B-2..B-4 cumulative), B-6 (B-5..B-6 cumulative): `scripts/emit_sweep.py` default arm (`--ref-bin` base edac5b629) rc 0 with 0 movers on every stream. Lever arm (`--harness=product --streams c-default,stderr`) 0 movers. Logs: `$PCREC_TMPDIR/scratch/u3bb/sweepB{1,4,6}.out`; script `u3bb_evidence/sweep.sh`.
- B-7 (`sw/B7`, base edac5b629; population 7987 argv, the corpus plus `product_reseed.rxt`):
  - Default arm: rc 0, 0 movers on every stream, self-check PASSED at full reach.
  - Lever arm: rc 1 (expected: it moves). c-default has 260 mover keys and 3 asymmetric keys; c-vm moves 0 stamps; stderr has 3 movers.
  - C-B3: the c-default movers are 153 DISTINCT patterns (`u3bb_evidence/b7_mover_patterns.txt`, keys in `b7_lever_movers.txt`). Set-compared to the census's 148 (`u3bdplan_evidence/out/census_movers.tsv` 146 plus `(?<![\s\S]{2})c+` and `(?<=(?s).{3})x`), the list EQUALS the 148 exactly. The other 5 are new patterns from this lane's `product_reseed.rxt`, so the census could not see them: `(?<!item )done`, `(?<=YZQW)(?:bYZQW)*[^b]`, `(?<=ab)c\b`, `(?<=abc)(?<!xabc)y*`, `(?<=abc)\b`. (The first raw diff showed 3 UTF-8 patterns on both sides; the census file had been read as Latin-1. Decoded, they are the same three.)
  - The 3 asymmetric keys and the 3 stderr movers are the same three new pinned witnesses: `(?<=xy)x(?!ab)ac`, `(?<=xy)x(?!ab)a[bc]`, `(?<=xy)xy/users\d+`. At BASE the lever REFUSES them with an internal error ("a prefilter keeps a re-entry site at a negative K"). At B-7 they compile to `run-pinned[-bounded]`, which is the `pinned-reach` construction. The default arm compiles them identically at base and B-7.
- C-B3 / C-B4 census: census.py re-run with the B-7 harness as its third arm (`u3bb_evidence/cb4_census_b7.tsv`; 6164 distinct patterns, `== census DONE 6164`).
  - The base lever moved to B-7 on 156 rows. 153 are the sweep's movers: `memchr`->`handoff` 76, `byte-class`->`handoff` 60, `none`->`handoff` 9, `memchr-bounded`->`handoff` 8. All 153 are primed; 151 read `s0-fresh` HOLDS. The census's own reader (`fresh_fact2.py`) cannot read 2, but the build's admission is the fact, and the B-5 gate agrees on every primed row. The other 3 rows are `ERR`->`run-pinned[-bounded]` (the witnesses above).
  - C-B4: rows where either arm is `vm` and a stamp moved: 0. PASS.

## B-8 measurement
OWED: queue job `400-main-u3bb-b8` (`u3bb_evidence/b8_cells.sh`). It runs not before 2026-12-11T01:00, between 01:00 and 07:00 only. It records `scripts/loadshame --present` first. Output: `$PCREC_TMPDIR/scratch/u3bb/b8/b8.tsv` (completion line `B8_DONE`; any `ANSWER DIFF` line is red).

A DAYTIME SMOKE of the same script ran unpinned against the window rule, by accident: I meant 1 iteration and got the full count. It overlapped another lane's job. It is NOT the B-8 record, only a check that the script runs and the answers agree: `u3bb_evidence/b8_daytime_smoke.tsv`, no ANSWER DIFF, loadshame "none present".

Its cycle ratios, lever (base lever) over twin, are indicative only:

| cell | lever (base lever) / twin |
|---|---|
| `grow-lb-ab64` short | x0.78 (x0.81) |
| `end-lb-c-z` short `-fno-rev-end` | x0.80 (x0.69) |
| `asr-lb-varwidth` short | x0.68 (x0.68) |
| `asr-lb-neg` short | x0.68 (x0.69) |
| `lkb-neg` short | x0.76 (x0.72) |
| `grow-lb-a300` large | x0.65 (x0.73) |

All six stay FASTER than the twin. `end-lb-c-z` short moves from x0.69 to x0.80 (`memchr-bounded` -> `handoff`), and `lkb-neg` short from x0.72 to x0.76. For both, the pinned night run is the figure.

## STATE AT HANDOFF
STATE: delivered (units B-1..B-7 built and committed; B-8 OWED as a queued timing run).
- Commits on lane/u3bb, from main edac5b629: B-1 2a377f2e8, B-2 62f4dc81f, B-3 5902a6bbc, B-4 6b33d4f68, B-5 5ee0f7357 + bdee91fc5, B-6 3b41e888e, B-7 d6e36c964, pins 617aa98dd, then this report.
- OWED (queue keys; read the verdicts in `worktrees/.boxqueue/done/*-<key>/`):
  - `main-u3bb-test` (`200-main-u3bb-test`, make test on the B-7 tip)
  - `main-u3bb-mech` (`300-main-u3bb-mech`, after the test: 19 rows: S186 S3405 S3884 S3885 S4064 S4252 S4253 S4443 S4444 S4480 S4481 S4483-S4488 S468 S813, the new, re-aimed and neighbouring decline rows)
  - `main-u3bb-b8` (`400-main-u3bb-b8`, not before 2026-12-11T01:00; output `$PCREC_TMPDIR/scratch/u3bb/b8/b8.tsv`, completion line `B8_DONE`)
  - The B-8 figures go into checkers.md's cost table, and the inbox request follows them. Neither is done by this lane.
- Done in-lane: the lookaround gate under the lever (GREEN); emit_sweep in full at every unit (default 0 diff; lever movers = census 148 + 8 new-corpus patterns); census C-B4 0 vm movers; product-emit; product_check; the generated plants S4415/S4482; mech rows S4480/S4481 DETECTED.
- Deviations: S4481 is a one-edit row (see Checks). S4482 reds by a generated-code compile failure, not by answer. The C-B2 mech row (S4488) landed with B-7, as the B-4 commit said.
- Not done: local single-row mech runs of S4483-S4488 (they run in the queued mech job instead); a REACH_ONLY matrix.
- Rulings file: none named in the brief.
- 3d-D: nothing built.
