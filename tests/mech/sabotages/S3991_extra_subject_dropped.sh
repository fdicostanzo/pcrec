# S3991 -- [CHECKERS] K174 (2) (lane u2e2b1, 2026-12-04): product_check never runs a case's EXTRA subject
#
# Witness: tests/core/ (product_check.c's named line `FAIL: extra subjects:
# simulated for 0 of 1 cases with one`, r170 CHECKSNEW-7; and `x(?=y{300})`'s
# `dist_accepts` 1 is observed only on x y^300: without it that line is a
# sampling NOTE and the exact PASS/NOTE pins go red).
# Re-anchored by u2e2b1fix (r170 MEMSTRUCT-6 (b), 2026-12-04): the pool is
# `pool_open`/`next_subject`; the plant opens it with no extra owed.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3991
SAB_ID="S3991-extra-subject-dropped"
SAB_FILE="tests/core/product_check.c"
SAB_SUITES="core"
SAB_DESC='the extra subject (`extras[]`) is never simulated: `x(?=y{300})` cannot observe its distance accept'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3991."
SAB_REACH_POP='tests/core/product_check.c|"x[(][?]=y[{]300[}][)]"|2'
SAB_COUNT=1
SAB_BEFORE='    Pool p = { k->alpha, (int)strlen(k->alpha), 1, extra_of(k->pat), 0, 12345u };'
SAB_AFTER='    Pool p = { k->alpha, (int)strlen(k->alpha), 1, NULL, 0, 12345u };   /* SABOTAGE S3991 */'
