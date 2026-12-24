# S5259 (lane stampabi, 2026-12-23) -- K233: THE CHARACTER WALK HAS NO MACHINE FOR THE TABLE STAMP.
#
# `dfa_table_machines` forgets the island machines, so the stamp would say
# "none" beside two indexed tables. The emitter compares the stamp with the
# tables it wrote (`dfa_table_stamp_check`) and refuses the compile; the
# [table] check of run_dfa_stamps.sh sees every witness and walk gone.
SAB_ID="S5259-char-walk-tables-unstamped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="dfastamps"
SAB_DESC="the table stamp folds over the path members alone, which name no island machine"
SAB_DOC_FIGURE="PREDICTED: dfastamps [table] red: the character-walk witnesses do not compile as DFA artifacts and the walk floor fails."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cx->job->dfa.island) {
        out[n++] = &cx->job->dfa;'
SAB_AFTER='    if (0 && cx->job->dfa.island) {   /* SABOTAGE S5259 */
        out[n++] = &cx->job->dfa;'
