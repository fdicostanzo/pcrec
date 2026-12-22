#!/usr/bin/env bash
# S4703 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-hull-marked-exact.
#
# WHAT IT BREAKS. a union (hull) context position is marked EXACT (D168: a hull is never exact).
#
# WHERE IT IS SEEN. `(?<=ab|xyz)c` states `99=2:[97,121][98,122]`, no `!`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4703-lc-hull-marked-exact"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='a union (hull) context position is marked EXACT (D168: a hull is never exact)'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4703."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (same && ex) e->exact |= (unsigned char)(1u << d);'
SAB_AFTER='        if (ex) e->exact |= (unsigned char)(1u << d);   /* SABOTAGE S4703 */'
