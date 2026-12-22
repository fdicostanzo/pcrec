#!/usr/bin/env bash
# S5001 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- `prod_open` READS EVERY SIDE BUT CONSUMED AS UPCOMING.
#
# No answer moves: a span-only reverse machine gets a resolve phase it never needs. Detector: span_check's facts line ("has a resolve
# phase"), on every span-only program, `named`'s first one and all of the split family (whose machine is the attempt one) included.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5001-prod-open-two-way"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='a span'"'"'s checker opens the product as an upcoming one'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5001."
SAB_REACH_POP='tests/bool_ops/span_check.c|[{] "a[+]&[(][?]:aa[)][*]"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pr->upcoming |= side == CHK_UPCOMING;'
SAB_AFTER='        pr->upcoming |= side != CHK_CONSUMED;'
