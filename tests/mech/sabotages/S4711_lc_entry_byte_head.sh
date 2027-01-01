#!/usr/bin/env bash
# S4711 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-entry-byte-head.
#
# WHAT IT BREAKS. a widened member's byte is read from its FIRST term (a context term), so the landmark, its K and the handoff read the wrong byte.
#
# WHERE IT IS SEEN. tests/lookaround/landctx_answers.rxt (a member with a stated context): the .rxt corpus (libpcre2's answers).
SAB_ID="S4711-lc-entry-byte-head"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/landctx_answers.rxt"
SAB_DESC='a widened member'\''s byte is read from its FIRST term (a context term), so the landmark, its K and the handoff read the wrong byte'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4711."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_memfn_pres_kind(p) == PCREC_PRES_RUN ? -1 : mf_term_byte(&p->term[p->nterm - 1]);'
SAB_AFTER='    return pcrec_memfn_pres_kind(p) == PCREC_PRES_RUN ? -1 : mf_term_byte(&p->term[0]);   /* SABOTAGE S4711 */'
