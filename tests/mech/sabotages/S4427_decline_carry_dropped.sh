# S4427 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product carries no WHY: RX_ENGINE_WHY reverts to today's node text (r193 F4)
#
# Witness: The declined pins' RX_ENGINE_WHY loses its `lookaround DFA: ` site text.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4427
SAB_ID="S4427-decline-carry-dropped"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product carries no WHY: RX_ENGINE_WHY reverts to today'"'"'s node text (r193 F4) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4427."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'A-x65'"'"', '"'"'auto'"'"', '"'"'A'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='                FIT_CARRY_LOOKWHY, false, false, FIT_COMP_KEEP },'
SAB_AFTER='                0, false, false, FIT_COMP_KEEP },'
