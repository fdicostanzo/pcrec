#!/usr/bin/env bash
# S6054 (lane featmix, 2026-12-31) -- [FACT-PROOF] `a{3,6}b` is said to hold its `b` within 5 bytes. run_facts_checks, run_prechecks and run_startset_checks miss it (interuse_report.md).
SAB_ID="S6054-repeat-distance-one-short"
SAB_FILE="src/facts/req.c"
SAB_SUITES="factproof"
SAB_DESC='a repeat whose greatest count is 6 or 7 counts one copy less in the needed byte'"'"'s distance'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6054."
SAB_REACH_POP='tests/mrl/08_nomatch.rxt|a[{]3,6[}]b|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    o.rg = tl.rg;   /* span_arms L1 (D-3): from the decomposition ending in `X^c` */
    o.maxw = rr_rep_w(n, b.maxw);'
SAB_AFTER='    o.rg = tl.rg;   /* span_arms L1 (D-3): from the decomposition ending in `X^c` */
    o.maxw = rr_rep_w(n == 6 || n == 7 ? n - 1 : n, b.maxw);'
