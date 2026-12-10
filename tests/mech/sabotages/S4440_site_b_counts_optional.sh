# S4440 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): site B counts optional machines: layered k = 4's count 9,174 -> 9,479 (its match-here, a trace pin)
#
# Witness: w-acells-opt reads 9,479.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4440
SAB_ID="S4440-site-b-counts-optional"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="declinepins"
SAB_DESC='site B counts optional machines: layered k = 4'"'"'s count 9,174 -> 9,479 (its match-here, a trace pin) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4440."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|w-acells-opt|1'
SAB_COUNT=1
SAB_BEFORE='    if (optional) return;'
SAB_AFTER='    if (0 && optional) return; /* SABOTAGE S4440 */'
