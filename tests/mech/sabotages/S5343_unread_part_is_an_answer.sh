# S5343 -- [K235] a file that a part could not read ends the row, so the compile ships the plain form.
# Witness: tests/compound/compound_drive.c `walk-faults`.
SAB_ID="S5343-unread-part-is-an-answer"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k235"
SAB_DESC='a file that a part could not read ends the row, so the compile ships the plain form'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5343."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|^"\$DRIVE" walk-faults|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_INTERNAL:
    case PCREC_CAUSE_UNREAD:'
SAB_AFTER='    case PCREC_CAUSE_UNREAD:
        return;   /* SABOTAGE S5343 */
    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_INTERNAL:'
