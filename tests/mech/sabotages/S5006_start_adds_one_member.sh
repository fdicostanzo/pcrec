#!/usr/bin/env bash
# S5006 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- START ADDS THE FIRST FILTER'S MEMBER ONLY.
#
# An `&` further down is missed by TEST's assertion, an `&~` one filters nothing. Detector: programs with two filters: `named`
# `[ab]+&a.*&~.*b` on `aab` finds (0,3) instead of (0,2); the families ctx and chain.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5006-start-adds-one-member"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='the START arm of the closure passes 1 for the filter count'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5006."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[[]ab[]][+]&a[.][*]&~[.][*]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    pid = pay_edit(cl->p->pr, pid, at, c, k);'
SAB_AFTER='                    pid = pay_edit(cl->p->pr, pid, at, c, at == PE_TEST ? k : 1);'
