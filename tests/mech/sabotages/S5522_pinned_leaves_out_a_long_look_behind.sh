#!/usr/bin/env bash
# S5522 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the scan-choice row `pinned` leaves out a pattern anchored at 0 that holds a long look-behind.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `^\w+(?<=ab)c` reads `ordinary`.
SAB_ID="S5522-pinned-leaves-out-a-long-look-behind"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="facts"
SAB_DESC='the scan-choice row `pinned` leaves out a pattern anchored at 0 that holds a long look-behind'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5522."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_start_anchor(q->root) == PCREC_SANCH_BOT ||
           pcrec_emit_one_attempt(q->cx);'
SAB_AFTER='    return (pcrec_start_anchor(q->root) == PCREC_SANCH_BOT ||
            pcrec_emit_one_attempt(q->cx)) &&
           !pcrec_look_product_first_lb(q->cx);   /* SABOTAGE S5522 */'
