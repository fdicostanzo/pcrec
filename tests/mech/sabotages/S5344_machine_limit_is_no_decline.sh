# S5344 -- [K235] a machine over its state limit is a refusal and not a decline.
# Witness: tests/compound/compound_drive.c `walk-faults`.
SAB_ID="S5344-machine-limit-is-no-decline"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="compound"
SAB_DESC='a machine over its state limit is a refusal and not a decline'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5344."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|^"\$DRIVE" walk-faults|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_ctx_decline(cx, 0, "pattern too complex for the DFA engine (>%lld states; "'
SAB_AFTER='    pcrec_ctx_fail(cx, 0, "pattern too complex for the DFA engine (>%lld states; "   /* SABOTAGE S5344 */'
