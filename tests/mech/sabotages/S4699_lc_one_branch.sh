#!/usr/bin/env bash
# S4699 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-one-branch.
#
# WHAT IT BREAKS. an alignment fork at a lookbehind-bearing alternation follows ONE branch, so a union context is stated as one branch's bytes (a match through the other branch is rejected).
#
# WHERE IT IS SEEN. `(?:(?<=b)|(?<=x))cd`'s member `d` (landmark_ctx `100=2:[98,120][99]!`) reads one branch: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4699-lc-one-branch"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='an alignment fork at a lookbehind-bearing alternation follows ONE branch, so a union context is stated as one branch'\''s bytes (a match through the other branch is rejected)'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4699."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                PCREC_SPINE_EACH(b, a, A_ALT) lc_fork(x, l, depth, NULL, false, b);'
SAB_AFTER='                PCREC_SPINE_EACH(b, a, A_ALT) { lc_fork(x, l, depth, NULL, false, b); break; }   /* SABOTAGE S4699 */'
