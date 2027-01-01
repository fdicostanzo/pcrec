#!/usr/bin/env bash
# S4712 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-member-ctx-reversed.
#
# WHAT IT BREAKS. a member's context terms are written in reverse offset order, so the check rejects every true hit of a non-palindromic context.
#
# WHERE IT IS SEEN. tests/lookaround/landctx_answers.rxt's `(?<=abc)z` on `abcz`: the .rxt corpus (libpcre2's answers).
SAB_ID="S4712-lc-member-ctx-reversed"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/landctx_answers.rxt"
SAB_DESC='a member'\''s context terms are written in reverse offset order, so the check rejects every true hit of a non-palindromic context'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4712."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_memfn_term_bits(&p[k].term[i], i - w, lc->member[b]->set[w - 1 - i],'
SAB_AFTER='            pcrec_memfn_term_bits(&p[k].term[i], i - w, lc->member[b]->set[i],   /* SABOTAGE S4712 */'
