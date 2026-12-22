#!/usr/bin/env bash
# S4790 (lane earlyrefuse2, 2026-12-21, review r274) -- a record's comments, tables and class reads count toward the early size.
#
# WHAT IT BREAKS. The early size is no longer a lower bound of the finished code.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 11 (floor check over the corpus).
SAB_ID="S4790-size-floor-counts-prose"
SAB_FILE="src/gen/vm_stmt.c"
SAB_SUITES="sizeterm"
SAB_DESC='a record'\''s comments, tables and class reads count toward the early size'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4790."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    size_t less = z.prose + z.tables + (b->simd_size.total - simd0->total);'
SAB_AFTER='    size_t less = 0; (void)simd0;   /* SABOTAGE S4790 */'
