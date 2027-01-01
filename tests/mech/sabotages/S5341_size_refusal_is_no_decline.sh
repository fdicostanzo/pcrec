# S5341 -- [K235] a part over the emitted-size limit is a refusal and not a decline, so a pattern whose plain form fits is refused.
# Witness: tests/compound/compound_drive.c `walk-faults`.
SAB_ID="S5341-size-refusal-is-no-decline"
SAB_FILE="src/core/compile.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k235"
SAB_DESC='a part over the emitted-size limit is a refusal and not a decline, so a pattern whose plain form fits is refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5341."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|^"\$DRIVE" walk-faults|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_ctx_decline(cx, pos, "%s", msg);'
SAB_AFTER='    pcrec_ctx_fail(cx, pos, "%s", msg);   /* SABOTAGE S5341 */'
