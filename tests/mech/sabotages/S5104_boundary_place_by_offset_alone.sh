#!/usr/bin/env bash
# S5104 (lane bool7dfix, 2026-12-23; docs/design/checkers/span_row.md, unit U7d, review r309) -- A UNICODE `\b` IN A DEFINITION IS NAMED BEFORE THE PATTERN'S OWN, when its offset into its own text is smaller (F4).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the definition `island_own`.
SAB_ID="S5104-boundary-place-by-offset-alone"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="boolops"
SAB_DESC='sr_island takes the node pcrec_island_needed chose, which compares offsets into two texts'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7dfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5104."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^def_one island_own|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const SpanHit h = pcrec_first_in_text(cx, root, is_island, NULL);'
SAB_AFTER='    const SpanHit h = pcrec_first_in_text(cx, root, is_node, pcrec_island_needed(cx, root));'
