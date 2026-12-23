#!/usr/bin/env bash
# S5099 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A CALL OF A GROUP INTO ITSELF IS TOLD TO WRITE THE GROUP OUT, where a flattened chain took the call out of the group (r298 F11).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 4 case `x&(a&b(?1)?)`.
SAB_ID="S5099-recursive-group-advised"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='row 4'\''s advice does not ask for a flattened chain'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5099."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^4	-	x&\(a&b|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='r == SPT_CALL && !w.flat &&'
SAB_AFTER='r == SPT_CALL &&'
