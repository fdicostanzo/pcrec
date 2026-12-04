# S3862 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03, V8; re-aimed r163 lane u2c2fix2, 2026-12-04, onto the receive table): a FAIL frame RECEIVES a decline, so a decline with no decline frame armed jumps into the FAIL frame unlabelled.
#
# Witness: tests/core/scope_check.c's frame drill (3) by message (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3862
SAB_ID="S3862-decline-any-frame-kind"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the receive table lets a FAIL frame receive a decline: a decline with no decline frame armed jumps into the FAIL frame unlabelled'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3862."
SAB_REACH_POP="tests/core/scope_check.c|exit_by_message\(.no decline frame armed.\)|2"
SAB_COUNT=1
SAB_BEFORE='    [PCREC_EXIT_DECLINE] = { [PCREC_FRAME_FAIL] = FR_REFUSE,  [PCREC_FRAME_DECLINE] = FR_RECEIVE },'
SAB_AFTER='    [PCREC_EXIT_DECLINE] = { [PCREC_FRAME_FAIL] = FR_RECEIVE /* SABOTAGE S3862 */, [PCREC_FRAME_DECLINE] = FR_RECEIVE },'
