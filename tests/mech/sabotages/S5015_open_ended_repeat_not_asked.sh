#!/usr/bin/env bash
# S5015 (lane unrollfit, 2026-12-22, K207) -- a repeat with an open end is not asked whether a smaller factor helps.
#
# WHAT IT BREAKS. `{3,}` nested seven deep is refused though K=1 fits.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh 3d, "small counts, open ends".
SAB_ID="S5015-open-ended-repeat-not-asked"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='a repeat with an open end is not asked whether a smaller factor helps'
SAB_DOC_FIGURE="FIG15 Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5015."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(COUNTER))) return false;
    const int k = v->unroll_k;'
SAB_AFTER='    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(COUNTER))) return false;
    if (a->u.rep.rmax < 0) return false;   /* SABOTAGE S5015 */
    const int k = v->unroll_k;'
