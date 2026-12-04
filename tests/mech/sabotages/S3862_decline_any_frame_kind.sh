# S3862 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): a decline jumps to the innermost frame WHATEVER ITS KIND (r160's coordinator plant V8): an optional decline with no decline frame lands in the FAIL frame with no diagnostic (a refusal with an empty message), the defect frame drill (3) names but could not see while "refused" meant "we landed in the FAIL frame" (r160 F-3).
#
# Witness: tests/core/scope_check.c's frame drill (3), read by its message
# (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3862
SAB_ID="S3862-decline-any-frame-kind"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='pcrec_frame_decline drops its kind test: a decline with no decline frame armed jumps into the FAIL frame unlabelled'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3862."
SAB_REACH_POP="tests/core/scope_check.c|exit_by_message\(.no decline frame armed.\)|2"
SAB_COUNT=1
SAB_BEFORE='    if (!f || f->kind != PCREC_FRAME_DECLINE)'
SAB_AFTER='    if (!f /* SABOTAGE S3862: kind test dropped */)'
