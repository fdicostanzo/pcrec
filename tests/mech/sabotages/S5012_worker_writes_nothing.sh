#!/usr/bin/env bash
# S5012 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- ONE WORKER OF THE CHECK STOPS EARLY AND SAYS IT IS FINE.
#
# The population of the check itself. Detector: the pinned count line of the family.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5012-worker-writes-nothing"
SAB_FILE="tests/bool_ops/span_answers.py"
SAB_SUITES="boolops"
SAB_DESC='span_answers.py leaves part 1 of the chain family with status 0 and no output'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5012."
SAB_REACH_POP='tests/bool_ops/span_counts.tsv|slice.chain|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    enc, ps, ss = family(name)'
SAB_AFTER='    if name == '"'"'chain'"'"' and part == 1: os._exit(0)
    enc, ps, ss = family(name)'
