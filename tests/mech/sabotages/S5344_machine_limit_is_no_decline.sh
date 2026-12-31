# S5344 -- [K235] a machine over a limit of the DFA build is a refusal and not a decline (the one raise of `decline_kinds[]`).
# Witness: tests/compound/compound_drive.c `walk-faults`.
SAB_ID="S5344-machine-limit-is-no-decline"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k235"
SAB_DESC='a machine over a limit of the DFA build is a refusal and not a decline'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5344."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|^"\$DRIVE" walk-faults|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_ctx_decline(cx, 0, "%s", said);'
SAB_AFTER='    pcrec_ctx_fail(cx, 0, "%s", said);   /* SABOTAGE S5344 */'
