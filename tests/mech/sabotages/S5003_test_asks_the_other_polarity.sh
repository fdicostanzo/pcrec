#!/usr/bin/env bash
# S5003 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- START AND TEST ASK FOR ONE ENTRY WITH DIFFERENT POLARITIES.
#
# r296 F7: the key alone would find START's entry and nothing would show it. Detector: `chk_entry`'s assertion on a hit, on every
# program.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5003-test-asks-the-other-polarity"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="boolops"
SAB_DESC='the TEST end asks with the polarity flipped'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5003."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                                sp->f[i].neg ? CHK_HOLDS_OUT : CHK_HOLDS_IN);
        if (i == 0) first = k;'
SAB_AFTER='                                sp->f[i].neg != (role == CHK_TEST) ? CHK_HOLDS_OUT : CHK_HOLDS_IN);
        if (i == 0) first = k;'
