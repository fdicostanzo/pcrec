#!/usr/bin/env bash
# S4994 (lane bool7bfix, 2026-12-22; review r298) -- THE SHAPE OF WHAT LIES RIGHT OF AN ANCHOR IS READ AFTER THE REWRITE: in `a$\Z&a` the `$` sees a settled `\Z` and becomes never.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c, `a$\Z&a`.
SAB_ID="S4994-right-shape-read-after-rewrite"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='the right element summary is read when resolve has already replaced the node'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4994."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|"a\$..Z&a"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const unsigned re = t->r->edge;   /* before the rewrite clears it */
            resolve(t->r, (EdgeView){ v.in, edge_cat(v.l, t->l->edge), v.r }, some);
            v.r = edge_cat(re, v.r);'
SAB_AFTER='            resolve(t->r, (EdgeView){ v.in, edge_cat(v.l, t->l->edge), v.r }, some);
            v.r = edge_cat(t->r->edge, v.r);'
