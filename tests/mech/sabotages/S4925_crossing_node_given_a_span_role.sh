#!/usr/bin/env bash
# S4925 (lane bool7a, 2026-12-22; docs/design/checkers/span_row.md, unit U7a) -- A NODE WHOSE ROLE AND SIDE DISAGREE.
#
# A span role stands exactly on a span's entry (U7c); the entry scan of `pcrec_build_dfa` refuses any other pair, and
# without it a node of a lookaround's entry would be read by its side alone. Detector: product_check's compiles fail.
SAB_ID="S4925-crossing-node-given-a-span-role"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="core"
SAB_DESC='a lookaround lowers to an N_CHK with the START role: the build entry scan refuses every checker-bearing machine'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7a_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4925."
SAB_REACH_POP='tests/core/product_check.c|a[(][?]=bc[)]b[?]|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return nfa_chk(b, chk, CHK_CROSS);'
SAB_AFTER='    return nfa_chk(b, chk, CHK_START);   /* SABOTAGE S4925 */'
