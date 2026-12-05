#!/usr/bin/env bash
# S4302 -- [CHECKERS] U2e-2 (i) r175 GENERAL-2 (lane u2e2b6fix, 2026-12-05): the `landing` decline site's DELETION plant (the coordinator's VLAND edit): RECOVER `landing`'s decline role emptied, so a primed forward machine takes the landing start; no answer moves (0 diff over 1.9M cells, r175), the artifact does
# Detector: tests/lookaround/run_product_emit.sh's DECLINE_REACH rows (five `a(?:c(?<=xac)|...)` shapes must carry RX_DFA_START "reverse-pass"): a STRUCTURAL net, the site being reached and answer-free.
# ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), prodemit 5 FAIL lines: all five DECLINE_REACH rows take RX_DFA_START "landing", not
# "reverse-pass" (`a(?:c(?<=xac)|b*)`, `a(?:c(?<=xac)|)d*`, `a(?:cc?(?<=xac)|)`, `a(?:c(?<=xac)|b|)`, `a(?:c(?<!xac)|)d*`).
# No answer cell is red (none moves).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4302
SAB_ID='S4302-landing-decline-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the landing decline site deleted: a primed forward machine takes the landing start (artifact moves, no answer)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4302.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product -p rx --features all -o r.c --pattern "a(?:c(?<=xac)|b*)" && grep -qF "RX_DFA_START \"reverse-pass\"" r.c && echo REACH-LANDING'
SAB_REACH_EXPECT='REACH-LANDING'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_LANDING, CDR_JOB_DFA },'
SAB_AFTER='      .decline = { PCREC_DSITE_LANDING, CDR_NONE },   /* SABOTAGE S4302 */'
