# S4436 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): site A disabled: the lower bound never declines; the A pins reach site B or C after building (the x65 pair's instructions pin is the opt-in card's)
#
# Witness: Every site-A pin-arm observes another site.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4436
SAB_ID="S4436-site-a-disabled"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="declinepins"
SAB_DESC='site A disabled: the lower bound never declines; the A pins reach site B or C after building (the x65 pair'"'"'s instructions pin is the opt-in card'"'"'s) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4436."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'A-x65'"'"', '"'"'auto'"'"', '"'"'A'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='        if (lb > limit) pcrec_look_lb_decline(cx, limit, lb);'
SAB_AFTER='        if (0 && lb > limit) pcrec_look_lb_decline(cx, limit, lb); /* SABOTAGE S4436 */'
