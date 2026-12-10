# S4433 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product sets dfa_disabled: the retry drops the prefilter DFA
#
# Witness: The declined pins whose today's artifact keeps a prefilter ship without it (stamp-normalized cmp).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4433
SAB_ID="S4433-decline-dd-set"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product sets dfa_disabled: the retry drops the prefilter DFA (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4433."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'A-x65'"'"', '"'"'auto'"'"', '"'"'A'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, PCREC_NO_LONG_LOOKAROUND_DFA,'
SAB_AFTER='      .sets = { FIT_DD_SET, FIT_CR_KEEP, FIT_SDR_KEEP, PCREC_NO_LONG_LOOKAROUND_DFA,'
