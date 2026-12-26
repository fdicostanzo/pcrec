#!/usr/bin/env bash
# S5522 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the scan-choice row `pinned` takes a pattern whose look-behind only the ordinary scan can host.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `^\w+(?<=ab)c` reads `pinned`.
SAB_ID="S5522-pinned-takes-a-long-look-behind"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="facts"
SAB_DESC='the scan-choice row `pinned` takes a pattern whose look-behind only the ordinary scan can host'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5522."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_emit_one_attempt(q->cx)) &&
           !pcrec_look_product_first_lb(q->cx);'
SAB_AFTER='            pcrec_emit_one_attempt(q->cx));   /* SABOTAGE S5522 */'
