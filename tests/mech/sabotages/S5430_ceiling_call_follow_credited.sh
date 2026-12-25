# S5430 (lane ceiling3, 2026-12-24) -- K236, r358: THE BYTES BEHIND A LINKED CALL COUNT AS RESERVED.
#
# The callee tests no length for what follows its caller.
# Witness: a call of (?:[abc]<4>)* in front of 14 fixed bytes (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5430-ceiling-call-follow-credited"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the fixed bytes behind a linked call count as out of its reach"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (a->u.call.link != CALL_SPLICE) cost_open(c);'
SAB_AFTER='    ;   /* SABOTAGE S5430 */'
