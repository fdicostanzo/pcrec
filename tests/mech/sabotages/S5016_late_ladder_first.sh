#!/usr/bin/env bash
# S5016 (lane unrollfit, 2026-12-22, K207) -- the late ladder is asked before the drop rows.
#
# WHAT IT BREAKS. A pattern a drop row fits ships at another factor: the bytes of a pattern that compiled before K207 move.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh 3d, "small counts, kept factor".
SAB_ID="S5016-late-ladder-first"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='the late ladder is asked before the drop rows'
SAB_DOC_FIGURE="FIG16 Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5016."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (to_ladder || (late_on && unroll_fits)) {'
SAB_AFTER='            if (to_ladder || (unroll_fits && (late_on || (st_rescue_ok && user_unroll_k == 0 &&   /* SABOTAGE S5016 */
                                                          !pcrec_flags_has(defo.flags, PCREC_NO_SIZE_TERM))))) {'
