# S4441 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product's on cell without FIT_L_SIZE: (?<=a.{13})x under the raised dial ships size-cap-retry (r193 F24)
#
# Witness: w-on-size stamps size-cap-retry, never declined-lookaround-dfa.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4441
SAB_ID="S4441-decline-on-without-size"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product'"'"'s on cell without FIT_L_SIZE: (?<=a.{13})x under the raised dial ships size-cap-retry (r193 F24) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4441."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|w-on-size|1'
SAB_COUNT=1
SAB_BEFORE='      .on = FIT_L_OVERFLOW | FIT_L_SIZE, .fof = FIT_FOF_OUT,'
SAB_AFTER='      .on = FIT_L_OVERFLOW, .fof = FIT_FOF_OUT,'
