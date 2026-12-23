#!/usr/bin/env bash
# S5108 (lane bool7dfix, 2026-12-23; docs/design/checkers/span_row.md, unit U7d, review r309) -- A RECURSIVE CALL BESIDE AN `&` IS TOLD TO WRITE ITS GROUP OUT, which never ends (F7).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 10 case `(b(?1)?)(?:a&a)`.
SAB_ID="S5108-recursive-call-told-to-write-out"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="boolops"
SAB_DESC='sr_unspliced does not ask whether the called group reaches itself'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7dfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5108."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^10	--no-captures	[(]b[(][?]1|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (i < 0 || pcrec_callgraph_cyclic(cx->callgraph, i)) return NULL;'
SAB_AFTER='    if (i < 0) return NULL;'
