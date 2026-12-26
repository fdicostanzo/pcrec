#!/usr/bin/env bash
# S5532 (lane caretua1fix, r383 F3; docs/design/caret_scan_design.md) -- a set with a long character among its members is read as its short ones alone.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?:^|(?<=[a\x{e9}]))x` reads `one-byte-before`.
SAB_ID="S5532-one-byte-before-drops-the-long-member"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="facts"
SAB_DESC='a set with a long character among its members is read as its short ones alone'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5532."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (r.hi > onebyte_max && in) sa_prev_add(&p, SA_MULTI);'
SAB_AFTER='        /* SABOTAGE S5532 */'
