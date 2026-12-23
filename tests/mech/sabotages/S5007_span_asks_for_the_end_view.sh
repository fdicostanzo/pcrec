#!/usr/bin/env bash
# S5007 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- A SPAN'S NODE ASKS FOR THE END-OF-SUBJECT VIEW.
#
# No answer moves; `(?:a+&(?:aa)*)b` grows from 5/4 states to 6/5 (span_row.md "Which code asks the wrong question"). Detector: that pin.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5007-span-asks-for-the-end-view"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='the entry scan sets has_end for every side but the consumed one'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5007."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                (ChkSide)nfa->chks[nfa->st[i].chk].side == CHK_UPCOMING)'
SAB_AFTER='                (ChkSide)nfa->chks[nfa->st[i].chk].side != CHK_CONSUMED)'
