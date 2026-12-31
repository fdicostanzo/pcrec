#!/usr/bin/env bash
# S5018 (lane unrollfit, 2026-12-22, K207) -- a refusal names --unroll=1 though the attempt at that factor was refused.
#
# WHAT IT BREAKS. The caller is sent to an option that does not help.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh 3d, "advice, --unroll=1 tried and too big".
SAB_ID="S5018-advice-without-a-fit"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a refusal names --unroll=1 though the attempt at that factor was refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5018."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                size_refusal_final(err, &late_ref, late_own, &raise_any, this_run->unroll_seen);'
SAB_AFTER='                size_refusal_final(err, &late_ref, late_own, &raise_any, 1);   /* SABOTAGE S5018 */'
