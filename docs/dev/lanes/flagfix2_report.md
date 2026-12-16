# flagfix2 report: r245 FIX-NOW findings on the [FLAG-DEMOTE] branch

Lane flagfix2 (sonnet), branch lane/flagfix2 cut from lane/flagtri4 at 359431f60. Review and rulings:
docs/dev/reviews/2026-12-16-r245-flagcode.md (main tree). Default emitted bytes did not move; no public flag was added.

## Summary

All FIX-NOW items are applied at the class level (PREMISE TEST held: the three selfchecks read `.deny` only).
One new sabotage row (S4600), S295 re-aimed to the real intake-mask line, S4575 made compiler-independent, a
new mech-runner field `SAB_REFUSAL_RE` required of every BUILD-REFUSED row (9 rows). `make strict` green;
core, registry, prechecks, fallbacktable, axes_registry_check, flag_access, harness_levers, anchors, cloud_population
all green at the final sha. NOT done by design (not mine): F9, F10, F19. Owed to the manager: the kit request for
`memfn/src/options.def:77` (F12, kit-owned, D146: "pcrec's -fno-req-set-lead until B3b" in the shipped
`--list-axes` memfn row `pres-set-lead`).

## Fix by id

- F1 f81a0c660: the three totality selfchecks (`emit_dfa.c` table-not-total, table-finish-not-total,
  table-recover-not-total) call `pcrec_row_deniable(c.deny, c.xdeny)`. Other readers of the old cell (listing
  rows at `emit_dfa.c` 13963/14059/14097/15723) already carry both cells. Row S4600 plants ONLY `.xdeny` on the
  always-applicable `reverse-pass` RECOVER row; by hand, the trace build prints `CANDORACLE table-not-total RECOVER`.
- F2 f81a0c660: `tests/lib/lever_bin.sh`: the sibling of the binary under test always wins; an inherited
  `$PCREC_HARNESS` is not read (a check wanting another harness passes it as BIN). Drilled with
  `PCREC_HARNESS=/nonexistent`: routes to `build/pcrec-harness`.
- F3 f81a0c660: `tests/core/run_core_tests.sh` (sanitizer-listed) takes its harness as the sibling of `$PCREC`, so
  `make ubsan/asan` run the sanitized pair; the same one-default spelling at the other 7 hard-wired sites
  (run_compound_unit, run_shell_checks, card_decline_cost, run_opt_werror, run_prechecks, card_plt_self,
  run_simd_floor).
- F4 ff2d07cc9: tuning.md [1¶3] and [0¶2], registry.md [7¶5], match_api.md [6¶16] (both the kept-set sentence and
  the broken sentence).
- F5 ff2d07cc9: registry.md [6¶3a] bit 45 is FREE.
- F6 a53cf658f: tuning.md [4¶1b] names every `(internal key x<n>)` section.
- F7 ff2d07cc9: the freed-bit rule (abi step + CHANGELOG line; 12 and 50 last) in tuning.md [4¶1b], a new
  registry.md [6¶3c] "The reserved block", and lib/CLAUDE.md.
- F8 ff2d07cc9: `tests/core/features_opt_check.c` check 6: nine freed/undefined bits x three patterns, each artifact
  byte-identical to the default's (run by run_core_tests.sh). The row is S295 (below).
- F11 b3ee2e6ae: `emit_vm.c` possessify DENIED row and `prune-ceiling` read `PCREC_XKEY(..)->lever`;
  the `scan-body`/`fold` listing text is spelling-free. Emit-ir bytes unchanged (same text).
- F12 ff2d07cc9 and b3ee2e6ae: CHANGELOG, axes_dump.c `cli_flag` header, run_axes.sh note, run_prechecks.sh §6
  header, S252/S92/S251/S4230 text, g2_simd_gen.c comment, studies/u3_island_twin note. run_presence.sh:9 was already
  right. The `options.def` string is the kit's: manager files the request.
- F13 8210e7664, 423b28504, a53cf658f: new `SAB_REFUSAL_RE` (run_sabotage_matrix.sh; REQUIRED for BUILD-REFUSED,
  forbidden otherwise; a build that fails with another error reads UNDETECTED ***UNEXPECTED***), set on all 9
  BUILD-REFUSED rows (S1186 S1187 S2910 S3261 S3262 S4574 S4575 S4576 S526) from their real build logs. S4575 now
  passes the key SET to `pcrec_opt_has` (incompatible argument type on every gcc; box gcc is 15.2, the CI image's
  gcc was not readable here). axes.def `#error` now says "must define".
- F14 cd3297b97: run_axes.sh's G9 heading leg compares (name, n) pairs against the axes.def rows.
- F15 cd3297b97: axes_registry_check.sh header says what the triple check proves and does not.
- F16 ff2d07cc9: S295 re-aimed to the intake-mask line in compile.c (the F8 row); text fixed.
- F17 cd3297b97: flag_demote_map.md 1.3 item 3 and G1 amended to the as-built FitSets shape.
- F18 (ii) ff2d07cc9: facts_listing.md 4.1.3 para 2 "is named INSTEAD of the key".
- F20 cd3297b97: `ap.error` in emit_sweep.py for a `--harness=` lever in `--extra`/`--extra-base` without `--axis-arm`.
- F21 ff2d07cc9: S4569/S4570/S4571 carry `SAB_EXPECT=DETECTED`.
- Also a53cf658f: tests/ci/cloud_mech_shards.tsv regenerated (S4600).

## Validation

Local, before the 06:45 reservation (all under `scripts/boxlock run`): `make strict` green; `m6read_check_sab_anchors`
green; `cloud_population.sh` green after the reweigh; `check_sab_reach_arms --selftest` green; flag_access_check
(57 keys, 0 raw reads) and harness_levers green; axes_registry_check 311/0; run_core_tests, run_registry_tests,
run_prechecks, run_fallback_table rc 0; `AXES=--harness=no-possessify run_axes.sh` on alternation.rxt answer-identical.
Single-row mech runs (matrix at HEAD): S295 DETECTED (core 1 fail); S4600 DETECTED (fallbacktable 97 fail);
S4569 DETECTED, S4570 DETECTED, S4571 DETECTED, S2910 DETECTED; all nine BUILD-REFUSED rows DETECTED by their declared guard.
The 08:00 re-run is not needed: no code changed after these runs except the final report commit.

## Cloud runs

Dispatched at 24b826e08 (the sha before this section's own commit; only this report differs), owner main, proven by
`git ls-remote origin 'refs/heads/cloud/main/*/flagfix2*'`: cloud/main/test/flagfix2, cloud/main/asan/flagfix2,
cloud/main/ubsan/flagfix2, cloud/main/axes/flagfix2, cloud/main/mechrows/flagfix2-rows.rows.S4600_S295_S4569_S4570_S4571_S2910_S526_S1186_S1187_S3261_S3262_S4574_S4575_S4576
(every row added or touched, plus the BUILD-REFUSED rows). Verdicts arrive as CLOUD-DONE; not waited on.

## STATE AT HANDOFF

Last ruling applied: none (the rulings file was empty). Branch lane/flagfix2, worktree clean after the report commit.
Not done: F9, F10, F19 (manager); the kit `options.def` request (F12); G6 arms of emit_sweep not re-run (no change to the
normalizer). Box used only before 06:45.

OWED: none
