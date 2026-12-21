# unit4 — [FLIP-LOSSES] unit 4 ((b)1): pcrec states the landmark context on every presence entry

Lane unit4 (opus), branch `lane/unit4`, 2026-12-20. Design: `docs/design/dfa_engine/flipcand_design.md` (H1, H6),
`docs/design/memfn/landctx_design.md` (rev 3.1, the kit seam). Rulings file `unit4_rulings.md`: empty at every
read (before each commit, before each run over 2 min, before this report); last R-n applied: none.

## Summary

- Two new E2 facts in a new owner file `src/facts/landctx.c`: `lookbehind_descs` (each positive lookbehind's
  width-grouped description and its placement: branch path, `unplaced:under-negative` / `under-optional`) and
  `landmark_ctx` (per presence entry, member bytes and the run: offsets -1..-8, EXACT iff every alignment gives
  the same exact sets, `+cutN` beyond 8, NOT stated for K<0 runs (`not:k-neg`), >16 alignments (`not:cap`), gap
  alignments (`not:gap`); `empty`; `never`). D212 (b): union positions are a FILTER only, never exact.
- `req_pres_spans` (src/gen/emit_dfa.c) reads `landmark_ctx` (non-pass read, `_stated`) and states the context on
  the MF_SITE_ABI 31 seam (member: w OPTIONAL context terms then the own term LAST; run: span start -w). The kit's
  landed PC1 row renders the early reject. `--memfn=no-pres-ctx` restores the pre-unit-4 bytes exactly
  (D212 add. 3).
- Movers (memfn arm, whole corpus): 161 byte / 188 utf8 patterns on c-default, 7 / 3 on c-vm. abi 116 -> 117
  (provisional: the merge owns the final number).
- Commits: 9613ef0d9 (4.1 facts, no emitted byte), 333ad9522 (4.2 the render + abi + spec + tests + sabotage),
  e51aed8cc ((A)/(B) identity self-pin), af3cde348 (timing instrument), 4.3 (the empty-position fix, suite
  repairs, pins, this report).
- [DESC-NODE-FACT] D77 trigger: FIRES BY ITS LETTER. The left line walk reads up to 64 bytes past the entry to
  count `cut` where 8 are stated, and `lookbehind_descs` and `landmark_ctx` each build their own node memo over
  desc.c's rule, so a node both read is described twice. Recommendation: do not build it now (the cost is
  compile time only and unmeasured); file it as register row 57 (proposed in architecture.md part 3, OPEN) and
  carry it at [CTX-SIDES-PRODUCER]'s start or a measured compile-time cost. Manager's call.

## Premise test

1. Before the change (after 4.1, facts only): `(?<=ab)c+`, main's default vs `--memfn=no-pres-ctx`: IDENTICAL
   (the statement alone moves no byte).
2. After 4.2: the pair DIFFERS (PC1: the memchr loop checking `subject[c-2]==97 && subject[c-1]==98`), and the
   deny's artifact is byte-identical to main's default (DENY-EQ-MAIN). Scratch:
   `$PCREC_TMPDIR/scratch/unit4/premise/`.

## Change

- `src/facts/landctx.c` (NEW): desc memo (`LcMemo`), lookbehind walk with placement, the consumed-position walk
  (`lc_pwalk`; CAT/REP edge chain), line walkers (`lc_line_*`, `LC_STACK` 48), per-instance meets, `lc_entry`.
- `src/facts/facts.h`, `facts.def` (rows LOOKBEHIND_DESCS core, LANDMARK_CTX derived with x20 deny),
  `facts_derive.h`, `facts.c` (store/why/derive/renderers, `pcrec_fact_landmark_ctx_stated`),
  `src/dump/facts_dump.c` (`decline:no-lookbehind`).
- `src/core/axes.def`: XAXIS 20 `--harness=no-landmark-ctx` (test lever withholding the fact; no public bit).
- `src/gen/emit_dfa.c`: `req_ctx_width`, the member/run context statement, `PCREC_ARTIFACT_ABI 117`; req-admit
  row 6 lists the fact deny. `src/gen/memfn_sites.c/.h`: `pcrec_memfn_term_bits`; MFPRES appends
  `ctx_w ctx_cut ctx_exact omin`.
- `src/core/limits.def`: reader hunks on PCREC_MAX_REQ_PIECES / PCREC_MAX_REQ_RUN_SCAN.
- Ride-along register: architecture.md part 3 row 57 (PROPOSED, the per-node description fact).
- BUG FOUND AND FIXED AT THE LANE (4.3): a stated context position NO BYTE CAN FILL (an empty class,
  `x[^\x00-\xff]y`, `(?<=[^\x00-\xff])x` in byte mode) reached the kit as an empty term; the kit refused the
  span and the compile failed with an internal error (default engine for the run, `--engine=vm` for both; seen as
  regen_pins.py's d3 census byte/c-vm failed compiles 578 -> 580, and two startset-manifest rows LOST). Defect
  class: an impossible position stated as a context instead of the fact's own `never` state. Fix: `lc_entry`
  states `never` with no context when any stated position's union is empty (withholding is always answer-safe).
  Sibling sites: one (members and the run both go through `lc_entry`). Fixtures + facts_listing §4.1.2¶8e gloss +
  S4714.
- DESIGN DISAGREEMENT pinned (report to the design owner): `(?<=(?<=a)b)c` renders `L1@=1:[98];L2@=1:[97]!`:
  desc.c's zero group is not exact, where the design text marked L1 exact. The fixture pins the code's
  (conservative) value.

## Abi readers

Found by `grep -rn '\b116\b'` over src/ tests/ docs/spec/ scripts/ lib/ and the abi-word greps:
- `src/gen/emit_dfa.c` `PCREC_ARTIFACT_ABI` 116 -> 117.
- `docs/spec/match_api.md` §1¶7 guard block (three sites), the rx_info table's `abi` row, §6¶17 ("It is `117`").
- `tests/codegen/run_codegen_tests.sh` `ABI_EXPECT=117` and its failure-message narrative.
- `tests/mech/sabotages/S693_abi_not_bumped.sh` re-aimed (BEFORE 117 / AFTER 116).
- `tests/core/run_core_tests.sh` the twin-hash comment (normalized hashes held across 116 -> 117).
- `docs/dev/history/abi_changelog.md` new top entry.
- `tests/codegen/run_recursion_identity.sh` (B) FILEPIN and (A) ABASEPIN self-pinned to 333ad9522 (D207; the
  manager re-pins to the merge).
- Left as history (not readers): landctx_design.md, full_suite_ledger.md, memfn/docs/journal.md, lane/review files.

## Spec hunks

- `docs/spec/match_api.md` §6.3.7¶11: LEAST CANDIDATE = the least occurrence WHOSE STATED CONTEXT HOLDS; STATED
  CONTEXT defined; example `(?<=abc)z` on `xz..abcz` gives c=7, not 1; `--memfn=no-pres-ctx` counts every one.
- `docs/spec/facts_listing.md` §4.1.2¶8d (`lookbehind_descs`), ¶8e (`landmark_ctx`), §4.1.3¶3 `decline:no-lookbehind`.
- `docs/spec/tuning.md` §2.58 (landmark-ctx, internal key x20, NOT A RUNG) and §2.43¶3c EFFECT wording.
- `docs/spec/registry.md` §6¶8a: precheck-assign-byte and pres-ctx EFFECT rows.
- `src/core/limits.def` description hunks (above).

## Sabotage rows

S4699-S4714, each validated by an in-place plant (apply, build, run its detector, revert): all 16 DETECTED.
S3048 re-anchored (the run's positions now `w + j`).
- facts (run_facts_checks [facts-landctx]): S4699 lc_one_branch, S4700 lbdesc_negative_skipped, S4701
  lc_optional_lookbehind_placed, S4702 lc_offset_shift, S4703 lc_hull_marked_exact, S4704 lc_cut_silent, S4705
  lbdesc_negative_listed, S4706 lbdesc_ctx_any_as_prev, S4707 lbdesc_branch_path_ignored, S4708 lc_width_max,
  S4709 lc_kneg_stated, S4714 lc_empty_pos_stated.
- memfndeleg (run_deleg_sites check 7): S4710 lc_core_off.
- harness (answers): S4711 lc_entry_byte_head (1593 cases red), S4712 lc_member_ctx_reversed (455), S4713
  lc_run_ctx_reversed (1023).
- Unused: S4715-S4718. Design plants NOT landed as rows (no distinct detector reach today, or already covered):
  lc-wall-read-through, lc-pos-in-negative/lookaround-body, lc-cons-empty-at-0, lc-trace-insert,
  lc-alt-lookbehind-intersected, lc-char-grain, lc-branch-per-copy, lc-merged-one-path, lbdesc-nested-skipped,
  lc-unbounded-*; pdrule-split-as-copies is S4640.

## Checks

- `make strict`: PASS (after 4.1 and 4.2).
- `run_facts_checks.sh`: 22 pass / 0 fail (with [facts-landctx]: lookbehind_descs 28 rows, landmark_ctx 14 rows,
  floors and a planted control).
- `tests/registry/limits_check.sh` 45/0; `make test-registry` rc 0 (AXES_PIN 311 -> 317).
- `tests/memfn/run_deleg_sites.sh` 16/0 (check 7 with the context columns, planted control, population floors);
  `tests/memfn/run_rows.sh` 275/0 (PC1/PC2 rows stay `pending-site:[FLIP-LOSSES]-unit-4`: the N2 census in the
  manager's slot owes their `pcrec` reach and pcrec_floor).
- Answers: `tests/lookaround/landctx_answers.rxt` (libpcre2 10.46 via p2gen.py; T-LC23, T-LC24, subject edges,
  cut, union, K<0, dense) 91/0; harness over tests/lookaround (42 files) green; AXES `--memfn=no-pres-ctx` and
  `--harness=no-landmark-ctx` answer-identical; memfn arm floors re-measured (pres-ctx now DIFFER).
- `tests/ci/cloud_population.sh` green after `make cloud-reweight KIND=axes|mech`; `check_sab_reach_arms.py`
  green; `m6read_check_sab_anchors.py --plant-only` green.
- After the abi step (`boxlock run --label unit4-suites`, on 333ad9522): test-registry GREEN; test-codegen RED on
  TT-9 (run_landctx_fixtures.sh unlisted: now in san_excluded.txt) and SABANCHOR (S3048's anchor moved: re-anchored);
  test-rxtsource RED on the corpus pins (the new .rxt: regenerated by regen_pins.py) and one STORE-UNCOVERED utf8
  row (now `# pcre2-only`, verify_rxt 100%). Fixed in 4.3; the queued make test re-reads all three.
- `m6read_check_sab_anchors.py` (both halves) green after the re-anchor.
- Owed (queued): make test, the mech matrix, the timing plan.

## Timing plan

Job `main-unit4-timing` (`docs/dev/lanes/unit4_evidence/timing.py`), `boxqueue: not-before 2026-12-21T01:00`,
`--ready` refuses 20:00-01:00 and whenever `loadshame --present` names a watched application.
- Arms (one axis): A = `--memfn=no-pres-ctx` (byte-identical to main's default, premise (2)), B = default.
  A pattern whose two artifacts are byte-identical is `same-bytes`, untimed.
- Population: the census's 555 DFA-by-default keys, regimes rare / dense / lit / random / 512-byte chunks,
  instructions:u, one run per arm, A twice, 6 workers on cores 1-6.
- Representatives: every pcrec-bench lookflip pattern (incl. reach-dense, run-nlb-ab-cd4) plus jitloss
  `lkb-pos`, over lookflip's 14 throughput subjects, cycles:u, `taskset -c 7`, five runs per arm, A twice,
  rule-1 re-run; scalar judges, `-fmemfn-simd` reported (D210).
- Verdict: the design's frozen rule (x1.044). Output `$PCREC_TMPDIR/scratch/unit4/timing/verdict.txt`.
- NOTE: the brief's "bench classes F20/F21" did not resolve to a cell list in the tree; the job times the H6
  cells (lookflip incl. reach-dense and run-nlb-ab-cd4, lkb-pos). If F20/F21 name other cells, add them.
- Smoke (busy box, NOT a verdict): `grow-lb-a300` B/A 0.82-0.99 cycles; census `(?<=ab)c...` dense 0.64,
  lit 0.74, rare/random 0.995; answers identical.
- D186: a LOSE or UNDECIDED regime goes to the owner before any narrowing.

## STATE AT HANDOFF

- Branch `lane/unit4`, all work committed (HEAD = this report's commit). Worktree clean. The first
  maketest/mech jobs (queued on 4.2) were cancelled by me once the suite reds above were found; re-queued on 4.3.
- (A)/(B) identity pins name 81a92265d (4.3, the last src commit); 4.3 moved bytes only at the two never-matching patterns (which failed to
  compile on 4.2). The manager re-pins to the merge.
- Queued (owner main, prio 340): `main-unit4-maketest`, `main-unit4-mech` (S4699-S4714 + S693 + S3048),
  `main-unit4-timing` (not before 2026-12-21 01:00). Not waited on.
- Manager owes: merge (abi number final at merge; re-pin (A)/(B) to the merge), review r258, the N2 census for
  rows.tsv PC1/PC2, a ruling on register row 57 / [DESC-NODE-FACT], the history-index line is in this commit.
- Proposed numbers: none needed beyond register row 57.
