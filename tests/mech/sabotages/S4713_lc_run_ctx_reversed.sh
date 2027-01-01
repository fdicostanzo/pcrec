#!/usr/bin/env bash
# S4713 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-run-ctx-reversed.
#
# WHAT IT BREAKS. the run span's context positions are written in reverse offset order.
#
# WHERE IT IS SEEN. tests/lookaround/landctx_answers.rxt's `(?<=xy)abc+` on `xyabc`: the .rxt corpus (libpcre2's answers).
SAB_ID="S4713-lc-run-ctx-reversed"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/landctx_answers.rxt"
SAB_DESC='the run span'\''s context positions are written in reverse offset order'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4713."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_memfn_wpos_bits(cx, sp, j, lc->run->set[w - 1 - j]);'
SAB_AFTER='            pcrec_memfn_wpos_bits(cx, sp, j, lc->run->set[j]);   /* SABOTAGE S4713 */'
