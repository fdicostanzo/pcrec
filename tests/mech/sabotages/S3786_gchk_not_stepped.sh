# S3786 -- [CHECKERS] U2b (lane gfu2b, 2026-12-03): the worklist does not step the consumed-side tuple (gchk) on a byte: every lookbehind reads the start tuple, as if nothing had been consumed.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3786
# Re-anchored (lane u2c1, BUILD-KIND-ROW): the product's step moved from the
# transition loop into the build kind's `step_prod`; same statement, same plant.
SAB_ID="S3786-gchk-not-stepped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the worklist does not step the consumed-side tuple (gchk) on a byte: every lookbehind reads the start tuple, as if nothing had been consumed'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3786."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\)c|1"
SAB_COUNT=1
SAB_BEFORE='    *gchk = gchk_step(sc->pr, st->gchk, b);'
SAB_AFTER='    *gchk = ((void)gchk_step, st->gchk); /* SABOTAGE S3786 */'
