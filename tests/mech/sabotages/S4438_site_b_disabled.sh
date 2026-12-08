# S4438 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): site B disabled: the running count never declines; (?<=a[ab]{13})b* ships the lever's 920 KB artifact
#
# Witness: Every site-B pin-arm observes another site or an admit.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4438
SAB_ID="S4438-site-b-disabled"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="declinepins"
SAB_DESC='site B disabled: the running count never declines; (?<=a[ab]{13})b* ships the lever'"'"'s 920 KB artifact (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4438."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'B-aab13'"'"', '"'"'auto'"'"', '"'"'B'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='    if (cx->look_cells > lim)'
SAB_AFTER='    if (0 && cx->look_cells > lim) /* SABOTAGE S4438 */'
