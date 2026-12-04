# S3991 -- [CHECKERS] K174 (2) (lane u2e2b1, 2026-12-04): product_check never runs a case's EXTRA subject
#
# Witness: tests/core/ (product_check.c: `x(?=y{300})`'s `dist_accepts` 1 is
# observed only on x y^300; without it the line is a sampling NOTE and the
# exact PASS/NOTE pins go red).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3991
SAB_ID="S3991-extra-subject-dropped"
SAB_FILE="tests/core/product_check.c"
SAB_SUITES="core"
SAB_DESC='the extra subject (`extras[]`) is never simulated: `x(?=y{300})` cannot observe its distance accept'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3991."
SAB_REACH_POP='tests/core/product_check.c|"x[(][?]=y[{]300[}][)]"|2'
SAB_COUNT=1
SAB_BEFORE='    bool extra_done = xs == NULL;'
SAB_AFTER='    bool extra_done = true; (void)xs;   /* SABOTAGE S3991 */'
