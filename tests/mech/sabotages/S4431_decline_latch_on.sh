# S4431 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product latches the first overflow: the N1 note appears on (?<=a{8000})x (stream 8)
#
# Witness: The auto-budget pins' stderr gains the N1 note today's compile does not print.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4431
SAB_ID="S4431-decline-latch-on"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product latches the first overflow: the N1 note appears on (?<=a{8000})x (stream 8) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4431."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'C-a8000'"'"', '"'"'auto'"'"', '"'"'C'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='                FIT_CARRY_LOOKWHY, false, false, FIT_COMP_KEEP },'
SAB_AFTER='                FIT_CARRY_LOOKWHY, true, false, FIT_COMP_KEEP },'
