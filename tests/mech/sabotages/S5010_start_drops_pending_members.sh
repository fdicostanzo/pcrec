#!/usr/bin/env bash
# S5010 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- START FORGETS THE MEMBERS PENDING ABOVE ITS OWN.
#
# Met where a loop comes round to a span with a later checker's obligation pending, a lookahead's. Detector: the look family,
# `(?:(?:[ab]&(?:[ab])+)(?!ba))+` on `aba`.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5010-start-drops-pending-members"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_add does not put back the obligations of later checkers'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5010."
SAB_REACH_POP='tests/bool_ops/span_answers.py|one letter a pass|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int i = below; i < nobl; i++) n = obl_insert(tmp, n, o[2 * i], o[2 * i + 1]);'
SAB_AFTER='    if (k == 0) n = obl_insert(tmp, n, o[0], o[1]);'
