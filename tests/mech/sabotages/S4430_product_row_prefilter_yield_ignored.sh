# S4430 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): row 2's -fprefilter yield ignored: (?<=ab)c -fprefilter under the lever refuses (r193 F1)
#
# Witness: w-yield and every -fprefilter pin-arm differ from today's -fprefilter compile.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4430
SAB_ID="S4430-product-row-prefilter-yield-ignored"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="declinepins"
SAB_DESC='row 2'"'"'s -fprefilter yield ignored: (?<=ab)c -fprefilter under the lever refuses (r193 F1) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4430."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|w-yield|1'
SAB_COUNT=1
SAB_BEFORE='      PCREC_FORCE_PREFILTER, NULL },'
SAB_AFTER='      0, NULL }, /* SABOTAGE S4430 */'
