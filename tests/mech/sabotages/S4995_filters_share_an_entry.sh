#!/usr/bin/env bash
# S4995 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- TWO FILTERS OF ONE NODE SHARE A CHECKER ENTRY.
#
# The second ask names another body, which `chk_entry` refuses on a hit (r296 F7); span_check's entry list reads the same fault where the
# bodies agree. Detector: every program with two filters (`pins` entries, ctx, chain).
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S4995-filters-share-an-entry"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="boolops"
SAB_DESC='every filter is asked for as operand 0, so the second one hits the first'"'"'s entry'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4995."
SAB_REACH_POP='tests/bool_ops/span_check.c|x&~x|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const int k = chk_entry(b, a, i, sp->f[i].body, CHK_SPAN,'
SAB_AFTER='        const int k = chk_entry(b, a, 0, sp->f[i].body, CHK_SPAN,'
