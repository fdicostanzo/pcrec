# S4001 -- [CHECKERS] U2e-2 R6 (lane u2e2b1, 2026-12-04): the accept value kinds' cell rule collapses the value to the accept bit (a tagged machine's mark-distance set lost)
#
# Witness: tests/endmark/ (the B3 rows: a tagged rev-end walk decodes the
# end from the distance set).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4001
SAB_ID="S4001-accept-cell-drops-set"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="endmark"
SAB_DESC='acc_value_kinds[] cell rule reads accept != 0 (the tagged row loses the distance set; R6)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4001."
SAB_REACH_POP='tests/endmark/b3_rows.rxt|^pattern|20'
SAB_COUNT=1
SAB_BEFORE='static int avk_cell_accept(const Dfa *d, int s, int u) { return (int)d->st[s].up[u].accept; }'
SAB_AFTER='static int avk_cell_accept(const Dfa *d, int s, int u) { return d->st[s].up[u].accept != 0; }   /* SABOTAGE S4001 */'
# re-anchored by u2e2b3c (U2e-2 (c), 2026-12-04): the cell rule takes (machine, state, view)
