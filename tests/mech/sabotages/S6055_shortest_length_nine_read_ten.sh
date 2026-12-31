#!/usr/bin/env bash
# S6055 (lane featmix, 2026-12-31) -- [FACT-PROOF] the same three suites miss it (interuse_report.md). Detector: the `width` claims.
SAB_ID="S6055-shortest-length-nine-read-ten"
SAB_FILE="src/facts/kset.c"
SAB_SUITES="factproof"
SAB_DESC='the shortest length of a match is one too large when it is 9'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6055."
SAB_REACH_POP='tests/shown/repeats.rxt|^pattern|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (w.accept && *bmin < 0) *bmin = j;'
SAB_AFTER='if (w.accept && *bmin < 0) *bmin = j + (j == 9);'
