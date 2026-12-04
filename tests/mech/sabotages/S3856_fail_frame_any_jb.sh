# S3856 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): a FAIL frame may be armed on any jmp_buf: `pcrec_ctx_fail` jumps to `Ctx.jb` and reads no frame, so such a frame would receive nothing (r160 F-9).
#
# Witness: tests/core/scope_check.c's frame drill (6) (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3856
SAB_ID="S3856-fail-frame-any-jb"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='pcrec_frame_arm accepts a FAIL frame whose jb is not &cx->jb'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3856."
SAB_REACH_POP="tests/core/scope_check.c|FAIL recovery frame armed|1"
SAB_COUNT=1
SAB_BEFORE='    if (kind == PCREC_FRAME_FAIL && jb != &cx->jb) {'
SAB_AFTER='    if (0 /* SABOTAGE S3856 */ && kind == PCREC_FRAME_FAIL && jb != &cx->jb) {'
