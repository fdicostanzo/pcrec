#!/usr/bin/env bash
# S5530 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the start-anchor walk reads the body of a linked call as it does a spliced one's.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?(DEFINE)((?<=x)a(?1)?b))(?:^q|(?1)c)` is foreseen as `one-byte-before`.
SAB_ID="S5530-walk-reads-a-linked-call"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="facts"
SAB_DESC='the start-anchor walk reads the body of a linked call as it does a spliced one'\''s'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5530."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (!q->calls || a->u.call.link != CALL_SPLICE || !a->u.call.body) return acc;'
SAB_AFTER='            if (!q->calls || !a->u.call.body) return acc;   /* SABOTAGE S5530 */'
