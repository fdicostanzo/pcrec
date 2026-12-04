# S3949 -- [CHECKERS] r164 R-1 (lane u2efix, 2026-12-04): the never-match proof's reverse half reads row 0 (`s1u[]`) only, not every start-index column row
#
# Witness: tests/core/ (product_check.c's never-match line: 12 cases reach a primed reverse machine with every
# row-0 start dead, `z(?=ab)` among them, and each has libpcre2 positives); the start-reader census check
# (start_readers.tsv) also names the plant's hand read.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3949
SAB_ID="S3949-pair-empty-reverse-row0"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the never-match proof'"'"'s reverse half reads row 0 (s1u) only, not every start-index column row (r164 R-1)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3949."
SAB_REACH_POP='tests/core/product_check.c|"z\(\?=ab\)",|1'
SAB_COUNT=1
SAB_BEFORE='    return rd->s0 < 0 && pcrec_dfa_interior_dead(rd);'
SAB_AFTER='    { bool d0 = rd->s0 < 0; for (int u = 0; u < rd->natoms; u++) d0 = d0 && rd->s1u[u] < 0; return d0; }   /* SABOTAGE S3949 */'
