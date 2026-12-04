# S3835 -- [CHECKERS] U2c-2 (lane u2c2, 2026-12-03; re-aimed r163 lane u2c2fix2, 2026-12-04, when r160 U1's receive table became the one raise): a DECLINE frame RECEIVES the FAIL exit, so a refusal or an allocation failure inside an optional build is absorbed as an overflow (the K60 twin).
#
# Witness: tests/core/scope_check.c's frame drills (2) and (6) (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3835
SAB_ID="S3835-decline-frame-receives-failure"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the receive table lets a decline frame receive the FAIL exit: a failure inside an optional build is absorbed as an overflow (the K60 twin)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3835."
SAB_REACH_POP="tests/core/scope_check.c|pcrec_ctx_nomem\(&fx\);|2"
SAB_COUNT=1
SAB_BEFORE='    [PCREC_EXIT_FAIL]    = { [PCREC_FRAME_FAIL] = FR_RECEIVE, [PCREC_FRAME_DECLINE] = FR_PASS },'
SAB_AFTER='    [PCREC_EXIT_FAIL]    = { [PCREC_FRAME_FAIL] = FR_RECEIVE, [PCREC_FRAME_DECLINE] = FR_RECEIVE /* SABOTAGE S3835 */ },'
