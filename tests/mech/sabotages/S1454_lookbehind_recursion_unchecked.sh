# S1454 — the post-resolution pass never asks whether a lookbehind's length
# re-enters itself, so `(?<=(?R))x` compiles again (K127). Lane langfix2.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored to the judging walk's re-entry stop (§6.2.2 order 3,
# lj_edge): the K127 query IS that walk now ([vlb4 DC-9]), and postresolve's
# call of it cannot be planted without leaving the lookbehind unjudged (an
# internal error, still a refusal). A group that contains the reference, or
# is on the path, is read as a settled group: (?<=(?R))x compiles again.
SAB_ID="S1454-lookbehind-recursion-unchecked"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/recursion/inlookaround_self.rxt"
SAB_DESC='the judging walk'\''s re-entry stop reads the re-entered group as a settled one, so a lookbehind whose length depends on a group that contains it (K127) compiles'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): tests/recursion/inlookaround_self.rxt 14 FAIL cases (20 pass). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='    if (lj_contains(j, rid, lj_id(j, item)) || j->onpath[rid]) {
        *target = rid;
        return JS_REENTRY;
    }'
SAB_AFTER='    if (lj_contains(j, rid, lj_id(j, item)) || j->onpath[rid])   /* SABOTAGE S1454 */
        return lj_check(j, &j->fr[j->nfr - 1], item) ? JS_FAULT : JS_NONE;'
