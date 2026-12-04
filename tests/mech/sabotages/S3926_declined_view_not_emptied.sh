# S3926 -- [CHECKERS] r163 R-3 (lane u2c2fix2, 2026-12-04): a declined optional machine keeps advertising its interned states (`d->n`, the start ids) after the landing released every array they point at: a reader gating on `d->n` instead of `overflowed` reads freed memory.
#
# Witness: tests/core/product_check.c's one-state-cap line (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3926
SAB_ID="S3926-declined-view-not-emptied"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='pcrec_build_dfa'\''s decline landing leaves d->n and the start states as interned'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3926."
SAB_REACH_POP="tests/core/product_check.c|one-state-cap optional decline empties its view|1"
SAB_COUNT=1
SAB_BEFORE='        d->n = 0;
        d->s0 = -1;
'
SAB_AFTER='        /* SABOTAGE S3926: the view is kept */
'
