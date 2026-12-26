#!/usr/bin/env bash
# S5521 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the scan-choice row `pinned` does not ask whether the caller wants one attempt.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: part `f` of the split `(?:^|b)[a-c]+\d` reads `ordinary`.
SAB_ID="S5521-pinned-forgets-one-attempt"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="facts"
SAB_DESC='the scan-choice row `pinned` does not ask whether the caller wants one attempt'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5521."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return (pcrec_start_anchor(q->root) == PCREC_SANCH_BOT ||
            pcrec_emit_one_attempt(q->cx)) &&'
SAB_AFTER='    return (pcrec_start_anchor(q->root) == PCREC_SANCH_BOT   /* SABOTAGE S5521 */) &&'
