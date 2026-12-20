# lc1bfix: review r257's FIX-NOW items on R-55 unit LC-1b

Lane lc1bfix (opus), 2026-12-20, on lane/lc1bfix cut from lane/lc1b @ 0375bded9. Rulings: docs/dev/lanes/lc1bfix_rulings.md
R0. Review draft: `$PCREC_TMPDIR/scratch/kit/r257_draft.md` (critic texts in `scratch/crit-memfn-lc1b/review/`).

## Summary

Every R0 FIX-NOW item and the SOUND-1 DOC clause has landed, plus the optional G2PC_JOBS one-liner. No corpus byte moved
(emit_sweep: 0 movers on all 4 arms against 0375bded9). No interface or scaffolding byte moved, so `MF_SITE_ABI` stays 31
and there is no pcrec abi event (D207). The G2 pctx family's whole trace stream and its site files are byte-identical to
the base's on all 11 passes. That covers 17,215 PCTX records. PCTX's `render=` now reads the record, and it prints the
same bytes.

- CHECKS-2: the design's LC-1b plants are committed.
  - run_g2_pctx.sh now holds 28 `plant_spec` cases: S4670-S4693, S4695-S4698.
  - 26 of them are declared twins of mech rows.
  - S4686 (pick-leak) and S4698 (the `--drop oml` control) are runner-only. The design's plant list says why.
  - `--plants`: 28 named, 0 not detected.
- CHECKS-1: each row reads its own REACH token.
  - S4672 reads RUN-K1 (memchr_k1).
  - S4676 reads RENDER-PC2 (c_render on the oml0 and pab passes).
  - S4679 reads RUNG (prefix_rung on the x86-64-v3 pass, joined text-only).
- CHECKS-4: added run_arm_pins.sh check 14b (`pctx-member` under UBSan) and mech row S4694, the PC1-loop twin of S801.
- The house cleanup is one change.
  - P3 compares arm pointers.
  - P4 reads a `checks_cand` flag on `fn_rows[]` through `fn_body_checks(ct)`. The P4 assertion reads the same flag.
  - `kit_pc_ask` takes the BODY contract.
  - There is one `pc1_why()`, and `pc1_holds` is defined on it.
  - PC2's `deny` cause reads `kit_row_denied`, which is the walk's own deny test, moved out of `walk_row`.
- Ids: S4694 is the S801 twin. S4696-S4698 come from main's R1 (19 ids were needed; 16 were reserved at R0). No
  reserved id is unused: S4680-S4698 are all assigned.

## Fixes by finding id

- CHECKS-2 (r257): runner `memfn/tests/run_g2_pctx.sh`.
  - The 17 design plants and the control (from the critic's `ptree`) are cases with ids:
    - S4680 bound-member-only, S4681 bound-run-only, S4682 off-by-one, S4683 skip-inner, S4684 floor-run;
    - S4685 rest-leak, S4686 pick-leak, S4687 run-view, S4688 trace-lies, S4689 never-pc1;
    - S4690 ask-everywhere, S4691 rung-by-target, S4692 loop-under-deny, S4693 comment-pc2;
    - S4695 cmt-closed, S4696 no-member-sites, S4697 no-every-pos, S4698 control-oml.
  - Plumbing:
    - `plant_one` passes the join `--drop oml` for S4698.
    - The generator copy moved to `tests/g2/g2_pctx_gen.c`, under the copy root that mirrors memfn/. That lets
      `--plant-check` read it, and gives the generator plants' mech twins a tree path.
  - PPICK's expect was narrowed to the define refusal's own text. CTLOML's was narrowed to its pass's check lines.
  - Mech twins: 16 new rows, generated from the runner's own `--plant-check dump` so the twins are equal by construction.
  - Design: THE IDS paragraph and the runner-only reasons were added under "SABOTAGE ROWS".
  - Pins:
    - PLANT_PINS for run_g2_pctx.sh 10 -> 28;
    - m6read selftest literals 99 -> 117 and 49 -> 65;
    - `make cloud-reweight KIND=mech` regenerated tests/ci/cloud_mech_shards.tsv.
- CHECKS-1 (r257): `--reach` now also runs the pab, oml0 and x86-64-v3 default passes, and prints one token per
  population.
  - Tokens: MEMBER-PC1, RUN-PC1, RUN-K1, RUN-NEGOMIN, ROLE, NOASK-SITES, EVERY-POS, COMMENT-PC1, DENY, DENY-MEMBER,
    RENDER-PC2, RUNG, X86-PC1.
  - S4672 reads RUN-K1, S4676 reads RENDER-PC2 and S4679 reads RUNG. Each new row reads the token for its own witness.
  - REACH on the unplanted tree: all 13 tokens print.
  - REACH on the plants (run in place with a rebuilt lib, then restored):
    - S4672 planted: RUN-K1 prints.
    - S4676 planted: RENDER-PC2 prints. The join counts the EXPECTED PC2-by-render population, so it holds under the
      plant.
    - S4679 planted: RUNG is absent, because the refused rung sites leave the join. That is the expected shape: mech
      reads REACH on the clean tree, and the S4679 detector is the refusal itself.
- CHECKS-3 (r257): S4679's WHERE and the design row now name the define-time P4 assertion plus the `g.run` floor
  (275 -> 246 under the plant, the critic's plants_orig.log). They say THE EXACT CHECK never sees a rung site.
- CHECKS-4 (r257): two additions.
  - run_arm_pins.sh check 14b runs `pctx-member` under the same LMSAN flags. It covers a NULL subject at n = 0 and every
    subject of length 0..5 over {a,b,c,z} from every lo, against a ref written from the ASSIGN rule with the context.
    K35 literal: 7738 cases.
  - Mech row S4694 is S801's class at the PC1 loop line. Its anchor is the loop's own `" const void *...` opening.
  - Shown RED on the Mac by hand, with the plant applied and the lib rebuilt: run_arm_pins.sh gives 406 passed, 1 failed.
    The failure is check 2's `precheck/pctx-member.use moved`.
  - check 14b's UBSan leg cannot fire on the Mac. The Mac libc does not declare `memchr` nonnull, and a direct
    `memchr(NULL, c, 0)` test under `-fsanitize=undefined` ran clean. That leg is LINUX ONLY (see Linux legs).
- CONTRACT-1 (r257): compose.c `pc_trace` prints the landmark's `render=` from `kit_arm_contract(r->pc.render - 1)`.
  Non-landmark entries print the arm.
  - The design's THE RECORD now lists `entry` and says where PCTX's `render` comes from.
  - trace_format.md PCTX says the same.
  - G2's traces are byte-identical, so the source changed and the output did not.
- CONTRACT-2 (r257): tuning.md §2.43¶3c now reads "Among them are the pre-check's rows. `--memfn=no-precheck-assign-byte`:
  ... `--memfn=no-pres-ctx`: ...". It has no ordinal and no count.
- CONTRACT-3 (r257): run_rows.sh `ROWS_FLOOR` is raised 36 -> 38 with its history clause. Recount by the literal's own
  method (kit rows per table): 12 arms, 4 runcmp, 8 fn, 12 fd, 2 pc.
  - The coordinator's 37/39 counted one extra line. By this method, BASE has 36.
  - run_rows.sh: 275 passed, 0 failed.
- house-1/2/3 (r257), as one cleanup (memfn/src/presence.c, ofsskip.c, compose.c, kit.h):
  - P3: `pc1_why` tests `render == &precheck_assign_byte_arm || == &precheck_assign_arm`. These are pointers, with no
    name strings.
  - P4: `fn_row.checks_cand`, set 1 on fn-every-pos, fn-pair and fn-memchr.
    - `fn_body_checks(ct)` is its one reader by contract.
    - presence.c's P4 reads it, and so does ofsskip.c's P4 assertion, which replaces its old render-pointer list.
  - `kit_pc_ask(..., const gate_contract *body, ...)`: the record's `body` is found by pointer compare.
  - `pc1_why()` is the single home of P3-P4, and `pc1_holds` is `pc1_why() == KIT_PCW_NONE`.
    - The PC2 `why` is `kit_row_denied(&pc_table, PC_ROW_CHECK, ...) ? deny : pc1_why()`. The order is unchanged.
    - `kit_row_denied` is the walk's deny test, now walk_row's own helper (compose.c), so the deny is no longer
      re-asked by a separate spelling.
    - `PC_ROW_CHECK` / `PC_ROW_SKIP` name the rows (designated initializers).
  - Two mech anchors moved with the code:
    - S570 is now `return (d & denies) ||` in `kit_row_denied`.
    - S686 is now the fn_rows lines with the new column.
  - S4676 and S4679 were re-anchored.
  - m6read: 1793 sabotages, 0 stale; 117 runner plants, 65 twins; selftest 74 cases, 0 failed.
- SOUND-1 (r257, DOC): one clause in "The ASSIGN semantics". A TESTED run that is not the landmark gates from its run
  floor `[max(0, lo + omin), n)`, has no context, and is PC2 by role.
  - The D27 oracle (memfn/tests/g2/pctx_oracle/) is untouched. The G2 draw is PLAN, not this lane's.
- Optional (r257 house probed note): plant mode's per-plant JOBS now honours `G2PC_JOBS` (default 11 as before).
  G2PC_PLANT_JOBS is now documented.

## Byte identity

- emit_sweep: REF is `0375bded9` (lane/lc1b, built in scratch); CANDIDATE is the lane build. Script
  `scratch/lc1bfix/sweep.sh`, logs `scratch/lc1bfix/sweep/*.log`. Every arm: rc 0, SELF-CHECK PASSED, movers=0,
  asymmetric=0.

| arm | reach |
|---|---|
| plain byte | c-default 7,421, c-vm 7,421, emit-ir 7,445, composition 40 |
| plain utf8 | c-default 7,526, c-vm 7,477, emit-ir 7,501, composition 40 |
| `-fcomments` byte | c-default/c-vm 7,421, composition 40 |
| `-fcomments -fmemfn-simd=x86-64` | c-default/c-vm 7,421 |

- G2 pctx traces: the base runner and the lane runner were each run with G2PC_KEEP.
  - Every pass's `t/tgen.err` is byte-identical: 11 of 11 passes, 1,565 PCTX records per pass. This covers every
    `SEL/END table=pc` and PCTX record.
  - Every pass's `p/g2c_sites.c` is identical.
- `MF_SITE_ABI` 31, untouched. No change under memfn/include, lib, src or cli.

## Plants and mech

- `bash memfn/tests/run_g2_pctx.sh --plants` (log `scratch/lc1bfix/plants.log`): `plants: 28 named, 0 not detected by
  their detector`, EXIT=0.
  - Every plant is RED by its own pattern.
  - S4679 is LOUD (the P4 assertion), as CHECKS-3 now states.
  - S4686 is LOUD (the define refusal), by design.
- `--plant-check`: 28 plants, 31 edits, 0 bad.
- G2 pctx clean run (log `scratch/lc1bfix/g2lane.log`): checks passed 846,407, failed 0, 4 text-only passes.
- Reach: see CHECKS-1 above.
- S4694, by hand: RED by check 2's pin on the Mac (see CHECKS-4).
- mech: 29 rows = S4670-S4693 less S4686, S4694, S4695-S4697, S570, S686. Command:
  `PCREC_BOXLOCK=0 PROCS=4 MAKEFLAGS='CC=gcc-16' bash tests/mech/run_sabotage_matrix.sh <ids>`, log
  `scratch/lc1bfix/mech.log`. Verdict at 30709f97d: `COMPLETE: 29 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0)`, EXIT=0.
  - Every row: reach ok, DETECTED.
  - S4694 (memfnarms): 1 failed / 406 passed, by the pin.
  - S4679 (g2pres): reach ok, DETECTED.
- cloud population: all 4 kinds PASS after the reweight (mech: 90 shards hold 1,793 ids). check_sab_reach_arms.py and
  its --selftest: green.
- Other runs: make strict clean; test-registry rc 0; test-plan-lint 2 passed, 0 failed; summary_lint --drift 0;
  test-spec-history 11 passed.

## Linux legs for main

- run_arm_pins.sh check 14b under glibc: S4694, and S801 itself, should go red by the UBSan nonnull fault as well as by
  the pin. Command: `bash tests/memfn/run_arm_pins.sh` with the S4694 plant, or `run_sabotage_matrix.sh S4694`.
- run_g2_pctx.sh on x86 Linux: the x86 passes execute there.
  - S4691's EXACT leg and the c_rung/prefix_rung executed cells are UNREACHED on the Mac.
  - The owed x86 d./a. floors are re-measured there, as lc1b's report already owes.
- S4679 on Linux: still LOUD by the assertion. No EXACT line is expected (CHECKS-3).

## Charter vs committed

| item (R0) | committed |
|---|---|
| 1 CHECKS-2 runner cases + ids + mech twins, CTLOML via `jf`, runner-only reasons, unused ids | yes; 26 twins + 2 runner-only; S4696-S4698 per R1; no reserved id unused |
| 2 CHECKS-1 own-witness REACH for S4672/S4676/S4679, run on plant and unplanted | yes (planted S4679 drops RUNG, explained above) |
| 3 CHECKS-3 S4679 + design row text | yes |
| 4 CHECKS-4 pctx-member in check 14 + PC1 twin of S801, shown RED | yes (14b; S4694 RED on the Mac by the pin, the UBSan leg is Linux) |
| 5 CONTRACT-1 render from `site_rec.pc.render` + `entry` in THE RECORD | yes |
| 6 CONTRACT-2 ¶3c wording | yes |
| 7 CONTRACT-3 ROWS_FLOOR recount + history | yes (38) |
| 8 house-1/2/3 one cleanup, byte-identical | yes (0 movers, traces identical) |
| 9 SOUND-1 one design clause, oracle untouched | yes |
| 10 optional G2PC_JOBS in plant mode | yes |

## STATE AT HANDOFF

- Branch lane/lc1bfix, all committed. Last ruling applied: R1 (lc1bfix_rulings.md, re-read before this report:
  S4696-S4698 reserved; assigned to PNOMEM S4696, PNOEVERY S4697, CTLOML S4698).
- OWED: none.
- `worktrees/.mac-suite.lock` was removed at the end.
