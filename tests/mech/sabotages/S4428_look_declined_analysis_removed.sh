# S4428 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): the `look-declined` analyses row removed: the carried WHY is never read (r193 F4, the read's other half)
#
# Witness: The declined pins' RX_ENGINE_WHY reverts to today's node text.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4428
SAB_ID="S4428-look-declined-analysis-removed"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="declinepins"
SAB_DESC='the `look-declined` analyses row removed: the carried WHY is never read (r193 F4, the read'"'"'s other half) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4428."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'A-x65'"'"', '"'"'auto'"'"', '"'"'A'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='    { "look-declined", forces_look_declined, false, false, REC_NONE },'
SAB_AFTER='    /* SABOTAGE S4428 look-declined row removed */'
