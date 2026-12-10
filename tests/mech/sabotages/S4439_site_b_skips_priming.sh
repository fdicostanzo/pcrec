# S4439 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): site B skips the priming rows: m5904's count 8,401 -> 7,032 (a trace pin)
#
# Witness: w-acells-prime reads 7,032.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4439
SAB_ID="S4439-site-b-skips-priming"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="declinepins"
SAB_DESC='site B skips the priming rows: m5904'"'"'s count 8,401 -> 7,032 (a trace pin) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4439."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|w-acells-prime|1'
SAB_COUNT=1
SAB_BEFORE='    look_cells_charge(cx, pm->optional, (long long)t.n * ncls);'
SAB_AFTER='    /* SABOTAGE S4439 */'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='                look_cells_charge(cx, pm->optional, (long long)(t.n - counted) * ncls);'
SAB_AFTER2='                /* SABOTAGE S4439 */'
