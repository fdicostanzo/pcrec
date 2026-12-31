# S5340 -- [K235] a part refused where its whole pattern was not ends the row, so the compile ships the plain form and the fault is hidden.
# Witness: tests/compound/compound_drive.c `walk-faults`.
SAB_ID="S5340-part-refusal-is-an-answer"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k235"
SAB_DESC='a part refused where its whole pattern was not ends the row, so the compile ships the plain form and the fault is hidden'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5340."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|^"\$DRIVE" walk-faults|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case PCREC_CAUSE_REFUSED:
    case PCREC_CAUSE_NONE:
        pcrec_ctx_fail(w->cx'
SAB_AFTER='    case PCREC_CAUSE_REFUSED: return;   /* SABOTAGE S5340 */
    case PCREC_CAUSE_NONE:
        pcrec_ctx_fail(w->cx'
