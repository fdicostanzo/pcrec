# S4432 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product degrading with fof FIT_FOF_IN: --size-cap=refuse denies the row and the [SEL-1] rows stamp (r193 F14 (b), r194 F15)
#
# Witness: w-sizecap-refuse stamps the [SEL-1] value, never declined-lookaround-dfa.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4432
SAB_ID="S4432-decline-degrading-fof-in"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product degrading with fof FIT_FOF_IN: --size-cap=refuse denies the row and the [SEL-1] rows stamp (r193 F14 (b), r194 F15) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4432."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|w-sizecap-refuse|1'
SAB_COUNT=1
SAB_BEFORE='    { .name = "decline-product", .deny = 0, .degrading = false,'
SAB_AFTER='    { .name = "decline-product", .deny = 0, .degrading = true,'
SAB_FILE2="src/core/compile.c"
SAB_COUNT2=1
SAB_BEFORE2='      .on = FIT_L_OVERFLOW | FIT_L_SIZE, .fof = FIT_FOF_OUT,'
SAB_AFTER2='      .on = FIT_L_OVERFLOW | FIT_L_SIZE, .fof = FIT_FOF_IN,'
