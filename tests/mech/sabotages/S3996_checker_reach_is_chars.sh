# S3996 -- [CHECKERS] U2e-2 R4 (lane u2e2b1, 2026-12-04): the checker build recording the CHARACTER reach as the machine's byte reach
#
# Witness: tests/core/ (product_check.c's utf8-search@from line of
# `(?<=\xc3\xa9)c`: 2 bytes, 1 character; the priming window one byte short).
# r170 CHECKSNEW-4 (lane u2e2b1fix): ALSO the reach agreement line, now that its
# floor reads a run-level flag: "0 wider in bytes (floor 4)" under this plant
# (was "floor 0" and PASS, the floor reading a per-case flag).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3996
SAB_ID="S3996-checker-reach-is-chars"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="core"
SAB_DESC='checker_build records pcrec_look_reach_chars as PcrecChkMachine.reach (character reach read as byte reach on a UTF-8 body)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3996."
SAB_REACH_POP='tests/core/product_check.c|[(][?]<=[\\]xc3[\\]xa9[)]c"|1'
SAB_COUNT=1
SAB_BEFORE='    PcrecChkMachine own = { .n = bd->n, .start = bd->s0, .reach = reach,'
SAB_AFTER='    PcrecChkMachine own = { .n = bd->n, .start = bd->s0, .reach = ((void)reach, pcrec_look_reach_chars(cx, c->owner)),   /* SABOTAGE S3996 */'
