#!/usr/bin/env bash
# S5105 (lane bool7dfix, 2026-12-23; docs/design/checkers/span_row.md, unit U7d, review r309) -- THE REFUSAL OF A UNICODE `\b` IN A DEFINITION GIVES AN OFFSET INTO IT AND NO NAME (F4).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the definition `island`.
SAB_ID="S5105-boundary-forgets-the-definition"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="boolops"
SAB_DESC='sr_island drops the definition its hit stands in'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7dfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5105."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^def_one island  |1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    *at = place_of(cx, h);
    return "'\''&'\'' beside a'
SAB_AFTER='    *at = (SpanPlaceOf){ NULL, h.a->reg_at };
    return "'\''&'\'' beside a'
