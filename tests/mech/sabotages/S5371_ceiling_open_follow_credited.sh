# S5371 (lane ceiling, 2026-12-24) -- K236: BYTES AFTER A CUT GROUP OR A CALL ARE CREDITED.
#
# The follow-min stops at the edge of a cut group and of a call, so a loop
# inside takes the bytes that follow; credited, they pay for a need that is
# really there and the stamp is a few bytes too high.
SAB_ID="S5371-ceiling-open-follow-credited"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the fixed bytes behind a cut or a call count as reserved"
SAB_DOC_FIGURE="ceiling:1fail/0pass -- DETECTED (2026-12-24)"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!acc->open) acc->fixed += r->fixed;'
SAB_AFTER='    acc->fixed += r->fixed;   /* SABOTAGE S5371 */'
