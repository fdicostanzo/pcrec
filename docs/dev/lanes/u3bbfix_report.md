# Lane u3bbfix — review r208's rulings applied to U3 step 3d-B (lane/u3bb)

Lane u3bbfix (opus), 2026-12-10, in the existing worktree `worktrees/u3bb` (branch lane/u3bb, from tip c935b3e90). Brief: apply review r208's manager rulings (docs/dev/reviews/2026-12-10-r208-u3bb.md, "Manager rulings") to 3d-B, including K186's class-level fix. Binaries: BASE = main edac5b629 (`scratch/u3bb/base-*`), SUBJECT = c935b3e90 (`scratch/u3bbfix/subj/build/`), FIX = this lane's tip. Evidence: `docs/dev/lanes/u3bbfix_evidence/`.

## Summary

- CONTRACT-2 FIXED. The class is a precondition mirror widened with the predicate it mirrors: B-7 widened `pcrec_dfa_reseed_writes` to primed machines, and scan-edge precondition (8) read it through `pcrec_dfa_scan_state_written`, so every primed `handoff` mover lost its forward scan edge. On primed machines (8) now refuses a seed target only as the head of a BOUNDED chain, and only where the reseed can fire. The forward edge is back on all 7 movers that lost it, equal to BASE on every one of the 158 listed. `(?<=ab)a*` reads BASE's instructions again: 461.07M BASE, 761.08M SUBJECT, 461.09M FIX.
- K186 FIXED at the class level. One admission, `window_reseed_admitted`, now gates both RE-SEED-setting window alternatives. It is read from the keyed rows' own declines, so every member of the class declines cleanly or is admitted by the fact. The census over the cousins reads 4 internal errors on SUBJECT and 0 on FIX. The whole-corpus census is queued as `190-main-u3bbfix-census`. Step 4 now has the precondition "no lever internal error open".
- The rest of the ruled list is done: CHECK-1..4, CONTRACT-1 and CONTRACT-5, STRUCT-1/3/6/9, the FACT-1 trace, FACT-3's budget-exit case, C-B3/C-B4 committed as a check, and DOC for CHECK-5 and FACT-2. The PLAN rows are named in checkers.md with triggers: `s0-fresh-charge`, `hat-reseed-premise`, `reseed-kind` and `seeded-edge-fire`.
- Default streams: 0 movers on every stream (sweep `c2c`, FIX vs BASE). The tip sweep `c3` was still running at handoff (see STATE AT HANDOFF).

## Fixes by finding

| finding | commit | what |
|---|---|---|
| CONTRACT-2 (+ STRUCT-6) | 106ad2d31 | scanedge.c (8): on primed machines an unbounded head is exempt, and nothing is refused where `pf_reseed_can_fire` is false (CandPf `entry_first`: the handoff row fires only where the machine re-enters `s0`). `dfa_form_derive`'s agreement check reads the same narrowings, with row and `s1g` cells in two loops via `seed_cell_not_edge_head` (STRUCT-6). Seeded machines keep (8) whole (see below). S4487/S4488 re-aimed at `(?<!cc)c{8}d`. tuning.md §2.18¶5. B-8 gains `(?<=ab)a*`. |
| K186 = ANSWERS-2/CONTRACT-4 | efd0728d2 | `window_reseed_admitted` (emit_dfa.c), read by the RESEED alternative and PARKED's C-pin run in `pf_window_of`. known_issues.md K186. Census script + cousins. product_reseed.rxt gains the 4 cousins and the `(?<!cc)c{8}d` block. Pins regenerated (lost=0). |
| CHECK-1/CONTRACT-3, CHECK-2/3/4, CHECK-5 (DOC), C-B3/C-B4 | 9e6d68233 | run_product_emit.sh gains three sections: HYBRID (un-forced lever `((?<=xyz)a+xyz)` must compile as `hybrid`), STAMPS (`(?<!item )done` and `(?<=foo)bar` must read `handoff`) and DECLINED (K186 cousins: compile, carry no reseed). S4481 header (the one-edit choice) + REACH_POP. S4253 re-aimed. S186 gains `prodemit` (its backticked field fixed: it did not source). New row S4489 (WINDOW_RESEED emptied). Retirement texts and the dfa.c window-reseed/hat-reseed comments corrected. `lever_mover_check.py` + `lever_movers_3db.tsv`. |
| CONTRACT-1, CONTRACT-5 | ebb3bf45b | match_api.md §6.3.4¶3 and §6.3.7¶11 gain the primed exception. tuning.md §2.41¶8a cites §2.32¶1 and states the gate at K >= 0. tests/lookaround/CLAUDE.md corrected (product_edge block notes moved to NOTES.md for the 12 KB limit). |
| STRUCT-1/3/9 | 205c998cb | Reseed headers put back in place. `seed_prime_call`'s messages now name `seed_prime_call`. `req_k_clause` is the one home of the K-sign sentence. Emitted text is unchanged: the 60 movers' comment lines were diffed. |
| DOC (CHECK-5, FACT-2, PLAN rows) | 492cb9b6e | checkers.md: step-4 precondition, K186 note, reach-dense qualification, B-5 wording, open-list rows 8-11, and an "r208 corrections" block. |
| FACT-1 (trace), FACT-2, FACT-3 | 5659372ad | `pcrec_dfa_s0_fresh_over_budget` is the one home of the bound. `PcrecDfaFacts.s0_fresh_budget`, traced as `s0_fresh=0\|1\|budget`. product_check gains the N=7 case, counted as a budget exit (floor 1). Pins: 894/91 -> 896/106; collide 870/91 -> 872/106. |

CONTRACT-2's scope. The two narrowings of (8) are sound on SEEDED machines too, but there they move 50 DEFAULT artifacts (`\b(cat|dog)\b`: edge none -> bitmap; sweep `c2`, FIX vs BASE, default c-default movers 50). A default change is outside this lever fix, so the narrowings apply to primed machines only. Their seeded half is the PLAN row `seeded-edge-fire`. The pass's code and `seed_cell_not_edge_head` both carry the primed conjunct.

CONTRACT-2's list (`scan_edge_list.sh` / `.tsv`; the 153 B-7 lever movers plus the 5 newest product_reseed patterns; fields RX_DFA_SCAN_EDGE / `rx_forward_scan_edge:` count / forward edge-head guards):
- 146 are unchanged in all three builds.
- 7 lost the edge on SUBJECT and are back to BASE on FIX: `(?<=ab)a*`, `(?<=ab{3})b*`, `(?<=abc)(?<!xabc)y*`, `(?<!x{300})c+` (2 heads -> 1 -> 2), `(?<![a-z]{2})cat`, `(?<!a{2})b`, `(?<=(?s).{3})x`.
- `(?<!cc)c{8}d` has heads 3 on BASE, 1 on SUBJECT and 2 on FIX. The unbounded `c` run's head is restored. The bounded head that a firing reseed writes stays refused, by design: it is S4487/S4488's witness. Under those plants this pattern compiles to the internal error, and no corpus pattern does.
- The 4 K186 cousins are refused on BASE and SUBJECT and compile on FIX.

The perf measurement (`perf_driver.c`, `perf_ab_astar.out`): find-all of `(?<=ab)a*` over `(ab a{5000} c) x 200`, 20 repetitions, `taskset -c 7`, nice 5, `instructions:u`, 3 runs each. BASE 461,071,4xx; SUBJECT 761,083,54x (x1.65); FIX 461,091,4xx (x1.00004). 4000 matches in every build. The review's 23.87M -> 38.87M is the same ratio for a single repetition.

## K186

- The class: a window reply offered on a fact its consumers no longer share.
- The mechanism it broke: the decline table's rule that every reader of a hazard reads its row (`decline_rows[]`).
- Sibling sites: `grep -n 'MF_ENTRY_RESEED\|1 + parked_r' src/gen/emit_dfa.c` finds the two RE-SEED-setting alternatives of `pf_window_of`, reached through its two callers.
- The fix: both alternatives read `window_reseed_admitted`, which is true only where some NEXT row keyed by the reply (`PF_SCAN_OFS`) is admitted on the machine by its own `.decline`. Elsewhere the reply is PARKED alone, a clean decline.
- WINDOW_RESEED is now a pure price row. Emptied (S4489), it moves stamps only: 30 primed movers go `handoff` -> `offset-set`/`run-pinned`, and nothing refuses.

The census `tests/lookaround/lever_ierr_census.py` compiles every distinct `.rxt` pattern plus `lever_ierr_cousins.txt` (429 lines: the 5 named cousins and r208's answers-critic pools, deduplicated), under byte and utf8, under `--harness=product`. It is red on any `internal error` or timeout, and an empty population is red.
- Cousins-only control: SUBJECT reads `patterns=425 compiles=850 ierr=4` (red on the defect); FIX reads `ierr=0`.
- On BASE, `lever_mover_check.py` shows 7 corpus patterns refused by this class: the three run-pinned `(?<=xy)...` witnesses and the 4 cousins. All compile on FIX.
- The whole-corpus run is queue job `190-main-u3bbfix-census` (outputs in `scratch/u3bbfix/queue_out/`). It had not run at handoff, so its corpus count is OWED.

Witness rows: product_reseed.rxt's 4 cousin blocks (libpcre2 10.46 answers) and run_product_emit.sh's DECLINED list. Gate: checkers.md "Step 4 PRECONDITION [r208 ANSWERS-2 ruling]".

## Checks

| check | red on its defect (measured) | green on FIX |
|---|---|---|
| prodemit HYBRID (CHECK-1, C-B1's detector) | S4481 plant tree: "hybrid: `((?<=xyz)a+xyz)` does not compile un-forced ... a VM hybrid's DFA machine is primed" (`prodemit_plant_S4481.log`) | `hybrid: 1 lever VM hybrid(s) compile un-forced` |
| prodemit STAMPS (CHECK-3, S4489) | S4489 plant tree: "0 of 2 NEXT stamps as declared" (`prodemit_plant_S4489.log`) | `stamps: 2 NEXT stamps as declared` |
| prodemit DECLINED (K186) | SUBJECT refuses the 4 cousins (census control) | 4 declined; run 35 passed / 0 failed |
| lever_ierr_census.py | SUBJECT cousins: ierr=4 | ierr=0 (cousins); corpus run queued |
| lever_mover_check.py C-B3 | S4489 plant: unexpected 40, missing 31 | 189 rows = the declared list, unexpected 0 / missing 0 |
| lever_mover_check.py C-B4 | S4481 plant: vm 189 | vm 0 |
| product_check budget exit (FACT-3) | (floor 1; a decline the build mis-reads as walked would hit the letter's cap and count as unchecked, which is red) | 1 budget exit, both passes |
| S4487/S4488 re-aimed | the plants turn `(?<!cc)c{8}d` into the internal error "state 4 ... column row 1"; REACH verified at re-aim | queued in mech |
| S4253 re-aimed, S186 + prodemit | mech | queued in mech |

Tripwires green at 5659372ad: `scripts/m6read_check_sab_anchors.py` (rc 0), `scripts/check_sab_reach_arms.py` (green, after the S186 fix), `scripts/check_sab_after_idents.py`, `tests/core/start_readers_check.py`, `tests/ci/cloud_population.sh`, `make strict`, `scripts/regen_pins.py` (lost=0), `check_claudemd_size`.

Sweeps:
- `c2c` (before STRUCT-9 and FACT; the CONTRACT-2 and K186 code in): default FIX vs BASE has 0 movers and 0 asymmetric on every stream. Lever FIX vs SUBJECT: c-default has 10 mover rows (8 patterns: the 7 restorations + `(?<!cc)c{8}d`) and 4 asymmetric (the cousins); stderr has 4 movers (the cousins' internal error gone).
- Mover list re-derived: `lever_mover_check.py` FIX vs BASE gives 189 rows over 161 patterns = B-7's 153 + `(?<!cc)c{8}d` to handoff + 7 K186 refusals cleared; no `RX_DFA_SCAN_EDGE` stamp moves (`lever_mover_check.log`).
- Process lesson applied: each CONTRACT-2 mover's whole artifact was diffed. The `(?<!cc)c{8}d` diff is renumbering plus the restored unbounded edge.

S-ids used: S4489 (new). Re-aimed: S4253, S4487, S4488. Headers corrected: S186, S4481.

## STATE AT HANDOFF

- Tip: see the final commit of this report (lane/u3bb). Not merged, not pushed.
- OWED: `main-u3bbfix-test` (make test via perfrun, `200-main-u3bbfix-test`, hours guard 01:00-18:40).
- Queued, in chain: `300-main-u3bbfix-mech` (20 rows: S186 S468 S813 S3405 S3884 S3885 S4064 S4252 S4253 S4443 S4444 S4480 S4481 S4483-S4489; after the test), `310-main-u3bbfix-lookdiff` (the lookaround gate under the lever; after the test), `190-main-u3bbfix-census` (whole-corpus census + C-B3/C-B4 against BASE), `400-main-u3bbfix-b8` (B-8 with the `(?<=ab)a*` cell; not before 2026-12-11T01:00, 01:00-07:00).
- The lane's earlier jobs `main-u3bb-mech` and `main-u3bb-b8` were cancelled before this lane started, and `main-u3bb-test` was cancelled while it ran (RED by cancellation, not a verdict). The u3bbfix jobs above replace them.
- At handoff, the REACH_ONLY run on S186 S4253 S4481 S4487 S4488 S4489 (`scratch/u3bbfix/reach.log`) and the tip sweep `c3` (`scratch/u3bbfix/sweep_c3.out`) were waiting on the box lock behind another session's queue job. The mech job runs the same REACH checks.
- Not done: nothing ruled is left undone in code. The PLAN rows are named only, not filed in plan.md (the manager's).
