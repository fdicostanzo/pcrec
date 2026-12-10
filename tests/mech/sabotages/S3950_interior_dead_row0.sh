# S3950 -- [CHECKERS] r164 R-1 (lane u2efix, 2026-12-04): `pcrec_dfa_interior_dead` asks row 0 only: the "every start dead" question's one home stops reading the start-index column
#
# Witness: tests/core/ (product_check.c's never-match line, as S3949, through the accessor rather than a hand read).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3950
SAB_ID="S3950-interior-dead-row0"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='pcrec_dfa_interior_dead asks row 0 only (r164 R-1: the every-start-dead home stops reading the column)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3950."
SAB_REACH_POP='tests/core/product_check.c|"z\(\?=ab\)",|1'
SAB_COUNT=1
SAB_BEFORE='    const int rows = pcrec_dfa_seed_rows(d);'
SAB_AFTER='    const int rows = 1;   /* SABOTAGE S3950 */'
