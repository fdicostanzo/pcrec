#!/usr/bin/env bash
# S5103 (lane bool7dfix, 2026-12-23; docs/design/checkers/span_row.md, unit U7d, review r309) -- A CHAIN THREE DEEP IS FLATTENED ONE LEVEL ONLY, so its innermost chain stays a filter of a filter and a legal program is refused (F3).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the resolver, the tree of `a&(?:b&(?:c&~d))`.
SAB_ID="S5103-chain-in-chain-in-chain-kept"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='flat_add appends an inner chain'\''s operands without looking into them'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7dfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5103."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|^    [{] "a&[(][?]:b&[(][?]:c|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (; i < t->n; i++) flat_add(cx, to, t->f[i]);'
SAB_AFTER='    for (; i < t->n; i++) pcrec_bool_add(cx, &to->ops, t->f[i].body, t->f[i].neg, t->f[i].at);'
