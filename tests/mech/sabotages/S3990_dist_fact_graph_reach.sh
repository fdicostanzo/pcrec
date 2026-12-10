# S3990 -- [CHECKERS] K174 (1) (lane u2e2b1, 2026-12-04): `dist_accepts` read back as "some state, some view, adist != 0" (graph-wide, no run reachability)
#
# Witness: tests/core/ (product_check.c's facts line on `ab(?=cd)$|abcd`: the
# only nonzero-distance accept sits behind an EOL view's `c` edge).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3990
SAB_ID="S3990-dist-fact-graph-reach"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='`dist_accepts` computed over every state and view, not the run-reachable accepting views (K174 (1) reverted)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3990."
SAB_REACH_POP='tests/core/product_check.c|"ab[(][?]=cd[)][$][|]abcd"|1'
SAB_COUNT=1
# Re-anchored by lane k178fix (K178, 2026-12-06): the call gained the priming table argument; the plant is unchanged.
SAB_BEFORE='        d->facts.dist_accepts = dist_accept_reachable(cx, d, nfa->prime, reverse);'
SAB_AFTER='        (void)dist_accept_reachable; for (int si = 0; si < d->n; si++) for (int u = 0; u < d->natoms; u++) d->facts.dist_accepts |= d->st[si].up[u].adist != 0;   /* SABOTAGE S3990 */'
