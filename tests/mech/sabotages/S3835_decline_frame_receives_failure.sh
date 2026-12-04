# S3835 -- [CHECKERS] U2c-2 (lane u2c2, 2026-12-03): THE K60 TWIN (r159 U-3). A refusal or allocation failure lands in the INNERMOST frame, so an optional DFA build's DECLINE frame receives it and absorbs it as an overflow: the compile succeeds past a failed allocation. The signature is bound-INDEPENDENT (no cap is involved: any failure inside any optional build is absorbed).
#
# Witness: tests/core/scope_check.c's frame drill (2), a `pcrec_ctx_nomem`
# inside an armed decline frame must land in the FAIL frame (core). Also
# red under `alloc_check --decline` (W8, every window trial SUCCEEDED
# THROUGH), which is not in make test.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3835
SAB_ID="S3835-decline-frame-receives-failure"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC='pcrec_ctx_fail longjmps to the innermost recovery frame, so a decline frame receives refusals and allocation failures: a failure inside an optional build is absorbed as an overflow (the K60 twin)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3835."
SAB_REACH_POP="tests/core/scope_check.c|pcrec_ctx_nomem\(&fx\);|1"
SAB_COUNT=1
SAB_BEFORE='    longjmp(cx->jb, 1);
}'
SAB_AFTER='    longjmp(cx->frame ? *cx->frame->jb : cx->jb, 1); /* SABOTAGE S3835 */
}'
