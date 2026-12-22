#!/usr/bin/env bash
# S4794 (lane earlyrefuse2, 2026-12-21, review r274) -- the handoff answer given to an early stop leaves out the attempt loop's rows.
#
# WHAT IT BREAKS. The answer differs from what the emitter writes.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 11 (handoff answer over the corpus) and the handoff rows.
SAB_ID="S4794-early-handoff-answer-wrong"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="sizeterm"
SAB_DESC='the handoff answer given to an early stop leaves out the attempt loop'\''s rows'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4794."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           (req_use_whole(cx) || req_scan_reentered(cx));'
SAB_AFTER='           req_scan_reentered(cx);   /* SABOTAGE S4794 */'
