#!/usr/bin/env bash
# S4952 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- THE CAPTURES ROW ANSWERS FIRST: `(a)\1&aa` is told to pass --no-captures, which does not help.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the first row 10 case.
SAB_ID="S4952-captures-before-constructs"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="boolops"
SAB_DESC='two rows of span_refusals[] swapped'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4952."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^10	-	\(a\)|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { "vm-only",  sr_vm_only,  SPAN_NEEDS_VM },
    { "captures", sr_captures, " need the VM engine, which cannot run '\''&'\''; pass "
                               "--no-captures" },
'
SAB_AFTER='    { "captures", sr_captures, " need the VM engine, which cannot run '\''&'\''; pass "
                               "--no-captures" },
    { "vm-only",  sr_vm_only,  SPAN_NEEDS_VM },
'
