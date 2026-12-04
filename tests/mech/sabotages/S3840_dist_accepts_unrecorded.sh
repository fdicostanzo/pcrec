# S3840 -- [CHECKERS] U2c-3 (lane u2c3, 2026-12-03): the machine-fact record never records a distance-carrying (adist) accept: dist_accepts stays false on a machine whose lookaheads leave tentative accepts
#
# Witness: tests/core/product_check.c (vs libpcre2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3840
SAB_ID="S3840-dist-accepts-unrecorded"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the machine-fact record never records a distance-carrying (adist) accept: dist_accepts stays false on a machine whose lookaheads leave tentative accepts'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3840."
SAB_REACH_POP="tests/core/product_check.c|a\(\?=bc\)b\?|1"
SAB_COUNT=1
SAB_BEFORE='                if (d->st[si].up[u].adist != 0) d->facts.dist_accepts = true;'
SAB_AFTER='                if (d->st[si].up[u].adist != 0) d->facts.dist_accepts = false; /* SABOTAGE S3840 */'
