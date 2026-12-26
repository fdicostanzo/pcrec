#!/usr/bin/env bash
# S5526 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the scan-choice row `one-byte-before` counts bytes below 0x80 only, in every encoding.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?:^|(?<=\xe9))[a-c]+\d` in byte reads `ordinary`.
SAB_ID="S5526-one-byte-before-stops-at-0x80"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="facts"
SAB_DESC='the scan-choice row `one-byte-before` counts bytes below 0x80 only, in every encoding'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5526."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='               pcrec_enc_by_id(q->cx->opt->encoding)->onebyte_max);'
SAB_AFTER='               0x7F);   /* SABOTAGE S5526 */'
