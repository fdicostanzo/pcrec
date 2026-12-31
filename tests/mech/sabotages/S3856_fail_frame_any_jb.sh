# S3856 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03; re-aimed r163 lane u2c2fix2, 2026-12-04): the FAIL raise reads no frame. Before r160 U1 `pcrec_ctx_fail` jumped to `Ctx.jb` and a FAIL frame armed on another buffer received nothing (F-9 checked it at the arm); since U1 the raise walks the receive table, and this plant puts the hard-wired jump back, so the force loop's per-ask frame never receives its ask's failure and the listing refuses a compile that succeeded.
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness: tests/core/scope_check.c's frame drills (6)/(6b) (core) and
# tests/core/alloc_check.c W5, both rows (resource).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3856
SAB_ID="S3856-fail-frame-any-jb"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core resource"
SAB_GROUPS="resource:alloc"
SAB_DESC='pcrec_ctx_fail jumps to Ctx.jb and reads no frame: a FAIL frame armed on its own jmp_buf (the per-ask frame) receives nothing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3856."
SAB_REACH_POP='tests/core/scope_check.c|^ +pcrec_frame_arm\(&fx, &fx_ask, &fx_jb6, PCREC_FRAME_FAIL\);|1'
SAB_COUNT=1
SAB_BEFORE='    pcrec_frame_raise(cx, PCREC_EXIT_FAIL);
}'
SAB_AFTER='    longjmp(cx->jb, 1);   /* SABOTAGE S3856 */
}'
