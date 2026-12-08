# CRITIC checks: pinproof (r189)

## Findings

### CHECKS-1 (nit, maintenance, trivial effort) S4413's SAB_REACH covers only edit 1
CONFIRMED. S4413's SAB_REACH is byte-identical to S4255's (clean tree: `(?<!ab)c*` compiles to RX_DFA_START "reverse-pass"), so it proves the decline site is reached but says nothing about edit 2 (the assert read). On the clean tree the assert is never evaluated for this witness (pinned is declined); its reach is shown only by plant:S4255's compile failure. V1 (edit 2 alone) = SAME on the witness (3,3, "reverse-pass"), so edit 2's anchor staleness would be caught only by m6read_check_sab_anchors.py (it does check SAB_BEFORE2: rc=0, 1673 rows). Acceptable; no action needed beyond awareness.

### CHECKS-2 (nit, doc, trivial) S4413 header cites a lane report that will be pruned
CONFIRMED. tests/mech/sabotages/S4413_*.sh line 9 sources its hunt figures ("272 patterns ... 135 patterns / 255,368 cells wrong") to docs/dev/lanes/pinproof_report.md, a per-lane file; I could not verify those figures (denylisted). The row's other header claims are TRUE (checked below). Suggest the figures be marked as lane-report-sourced or re-run once.

## PROBED-AND-HELD

- Plants on witness `(?<!ab)c*` / `abc` from 2 (libpcre2 3,3), product lever: V1 (edit 2 alone) SAME (3,3, reverse-pass); plant:S223 SAME (3,3; only §7's wiring grep sees it); plant:S4255 LOUD (compile rc 1, "RECOVER row `pinned`'s P0 routing premise fails ... start-index rows 3"); plant:S4413 SILENT-MOVE (rc 0, RX_DFA_START "pinned", 2,3 wrong). Header claims of S4413 ("S4255 alone red as compile failure; assert read alone unreachable while decline stands") and of S4255's added note: TRUE.
- SAB_REACH: clean SUBJECT prints REACH-PINNED (S4413, S4255) and REACH-CALL-SITE-PRESENT (S223). On plants: S4255 compile error (no print), S4413 "pinned" (no print), S223 call-site grep no longer prints (checked: grep of the plant tree). No REACH prints on both clean and its own plant. (V1 prints REACH-PINNED, but V1 is not a row.)
- m6read_check_sab_anchors.py (run -I, output checks/anchors.out): rc 0, 1673 sabotages / 1748 anchor sites resolve, runner plants 81 ok.
- S223: SAB_AFTER contains neither `start_pinned_assert_routing(cx,` nor "P0 routing " (its text says "P0/P3 routing"), so it cannot itself satisfy §7's call-site grep. In SUBJECT emit_dfa.c `start_pinned_assert_routing(cx,` matches exactly one line (15030, the call; the definition reads `(Ctx *cx,`) and "P0 routing " exactly one line (10648, the message), so the message grep still binds to the live assert.
- cloud_mech_shards.tsv: `python3 -I tests/ci/cloud_units_plan.py mech --measured tests/ci/measured_mech.tsv --shards 90 --setup 35` (stdout, to my dir) is IDENTICAL to the committed file (only S4413 added as ESTIMATE; header counts 436->437).
- Only-falsifiable-form question: the assert is evaluated whenever the pinned row is selected, so any plant that removes the decline's effect hits it at compile time (S4255 = LOUD). The answer-red form needs the assert's primed read removed too (S4413); V1 alone is silent. Alternate pair (decline deleted + S223 call deleted) would be equivalent, no further answer-red form found. 10 compiles used of 400.

## End
CRITIC COMPLETE
