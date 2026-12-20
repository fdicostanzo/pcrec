#!/usr/bin/env bash
# S4710 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-statement-dropped (named lc-core-off until review r258 F8).
#
# NOT the design's lc-core-off (a context stated OUTSIDE the CORE, the
# OPTIONAL need / subject floor of the context terms): that statement site has
# no plant; its over-check direction is bound at the answer level by
# landctx_answers.rxt's EDGES block (`(?<=abc)z` on "z", "bcz", `ms 1..3`),
# recorded in flipcand_design.md "Sabotage rows" (r258 F8).
#
# WHAT IT BREAKS. the pre-check states no entry's context though the fact holds one (the emit reader drops it).
#
# WHERE IT IS SEEN. c10_presence.tsv's `(?<=abc)z` states ctx_w 3 (MFPRES): tests/memfn/run_deleg_sites.sh check 7 (tests/memfn/c10_presence.tsv's context columns).
SAB_ID="S4710-lc-statement-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="memfndeleg"
SAB_DESC='the pre-check states no entry'\''s context though the fact holds one (the emit reader drops it)'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4710."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!e || e->st != LC_STATED) return 0;'
SAB_AFTER='    if (1) return 0;   /* SABOTAGE S4710 */'
