# S4442 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product's on cell without FIT_L_OVERFLOW: every live site-C cap (N1, the NFA cap twice, the goto cap, the table-state cap) and sites A and B ship their own exit (r193 F24)
#
# Witness: w-on-n1, w-on-nfa-body, w-on-nfa-host, w-on-goto and w-on-table stamp the exit's own value; the A and B pins redden too.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4442
SAB_ID="S4442-decline-on-without-overflow"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product'"'"'s on cell without FIT_L_OVERFLOW: every live site-C cap (N1, the NFA cap twice, the goto cap, the table-state cap) and sites A and B ship their own exit (r193 F24) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4442."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|w-on-n1|1
tests/lookaround/run_decline_pins.py|w-on-nfa-body|1
tests/lookaround/run_decline_pins.py|w-on-nfa-host|1
tests/lookaround/run_decline_pins.py|w-on-goto|1
tests/lookaround/run_decline_pins.py|w-on-table|1'
SAB_COUNT=1
SAB_BEFORE='      .on = FIT_L_OVERFLOW | FIT_L_SIZE, .fof = FIT_FOF_OUT,'
SAB_AFTER='      .on = FIT_L_SIZE, .fof = FIT_FOF_OUT,'
