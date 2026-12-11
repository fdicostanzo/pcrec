# S4002 -- [CHECKERS] U2e-2 R7 (lane u2e2b1, 2026-12-04): cand_select stops reading the `.decline` column (every column row's decline lost at once)
#
# Witness: tests/core/ (start_readers_check.py's decline-site rule: exactly
# one column-read call; and run_core_tests.sh's decline-set rows under the
# levers: rev-end's row is a column row).
# r170 CHECKSNEW-3 (lane u2e2b1fix): SAB_REACH_POP re-aimed at the `colreads`
# clause, the one this plant turns red (`column reads 0 (want 1)`); it named
# the DECL_INIT initializer clause, which this plant does not touch.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4002
SAB_ID="S4002-decline-column-unread"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the one `.decline` column read in cand_row_declined removed (R7; the single reader since u3bbcol)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4002."
SAB_REACH_POP='tests/core/start_readers_check.py|colreads[.]append[(]f[)]|1'
SAB_COUNT=1
SAB_BEFORE='    return dm && pcrec_dfa_site_declines(dm, r->decline.site);'
SAB_AFTER='    return (void)dm, false;   /* SABOTAGE S4002: the decline column is not read */'
