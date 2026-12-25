#!/usr/bin/env bash
# S4950 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- `--count-groups` COUNTS THE GROUPS OF A PROGRAM THE COMPILE REFUSES.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the `--count-groups` cases.
# Until U7d (daa72785e) three lines reached it, two of them row 14 texts that left with that row; a count of a refused program
# is still what the plant gives (`(a)\1&b`: rc 0, `1`).
SAB_ID="S4950-count-groups-early-stop"
SAB_FILE="src/core/compile.c"
SAB_SUITES="boolops"
SAB_DESC='the describe route stops before engine selection'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4950."
SAB_REACH='"$PCREC" --features all,bool-ops --count-groups --pattern '\''(a)\1&b'\'' 2>&1 || :'
SAB_REACH_EXPECT="needs the VM engine, which cannot run '&' (pattern offset 3)"
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^[0-9]+.--count-groups.|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (describe_ncap && !cx.span && !pcrec_lookaround_any_pending(root)) {'
SAB_AFTER='        if (describe_ncap && !pcrec_lookaround_any_pending(root)) {'
