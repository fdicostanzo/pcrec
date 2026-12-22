#!/usr/bin/env bash
# S4706 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lbdesc-ctx-any-as-prev.
#
# WHAT IT BREAKS. every one-character context node (`\b`, a multiline `^`) is read as a positive lookbehind, so its set becomes a required previous byte.
#
# WHERE IT IS SEEN. `\bc` and `(?m)^c` list `none`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4706-lbdesc-ctx-any-as-prev"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='every one-character context node (`\b`, a multiline `^`) is read as a positive lookbehind, so its set becomes a required previous byte'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4706."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return a->k == A_CTX && a->u.ctx.fn == CTXFN_PREV;'
SAB_AFTER='    return a->k == A_CTX;   /* SABOTAGE S4706 */'
