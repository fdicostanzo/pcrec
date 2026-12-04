# S3857 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): the arena-top row applies to FAIL frames too: a FAIL landing releases the attempt's whole arena, and FIT_FORCE_NEXT then RESUMES that attempt over freed memory.
#
# Witness: tests/core/scope_check.c's frame drill (5) (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3857
SAB_ID="S3857-arena-top-at-fail"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the arena-top row'\''s kinds column names every frame kind: a FAIL landing releases the arena the resumed attempt reads'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3857."
SAB_REACH_POP="tests/core/scope_check.c|a FAIL landing keeps the arena|1"
SAB_COUNT=1
SAB_BEFORE='    [PCREC_UNWIND_ARENA_TOP]   = { "arena-top", KIND_BIT(PCREC_FRAME_DECLINE),'
SAB_AFTER='    [PCREC_UNWIND_ARENA_TOP]   = { "arena-top", ALL_KINDS /* SABOTAGE S3857 */,'
