# S4425 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product's cells PASS: a declined compile stamps the value today's compile would (stream 1)
#
# Witness: Every declined auto-arm pin then reads the admission/ladder row's RX_ENGINE_SEL, never "declined-lookaround-dfa".
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4425
SAB_ID="S4425-decline-cells-pass"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product'"'"'s cells PASS: a declined compile stamps the value today'"'"'s compile would (stream 1) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4425."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'B-aab13'"'"', '"'"'auto'"'"', '"'"'B'"'"'|1
tests/lookaround/run_decline_pins.py|'"'"'A-x65'"'"', '"'"'auto'"'"', '"'"'A'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='      .cells = { { ESEL_DECLINED_LOOK_DFA, ESEL_DECLINED_LOOK_DFA }, PFLW_PASS, NULL, true },'
SAB_AFTER='      .cells = { { ESEL_PASS, ESEL_PASS }, PFLW_PASS, NULL, true },'
