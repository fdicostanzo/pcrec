#!/usr/bin/env bash
# S4702 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-offset-shift.
#
# WHAT IT BREAKS. a placed group lands one offset further left, so every context position is read one byte off.
#
# WHERE IT IS SEEN. `(?<=ab)c+` states `99=2:[97]![98]!`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4702-lc-offset-shift"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='a placed group lands one offset further left, so every context position is read one byte off'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4702."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        int d = l->right ? (int)(i - d0) : (int)(d0 + 1 + i);'
SAB_AFTER='        int d = l->right ? (int)(i - d0) : (int)(d0 + 2 + i);   /* SABOTAGE S4702 */'
