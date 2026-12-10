# S3909 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): CHECKS-4: every stepped tuple is interned UNPROJECTED before the target projects it (GCHK_PENDING never used), charging the tuples the projection drops
#
# Witness: tests/core/product_check.c, the 8-distinct-lookbehind count row (re-aimed s3909tri 2026-12-09: since U3 s1 R1 the K=512 row shares one slot and the plant moved it by 2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3909
SAB_ID="S3909-gchk-pending-interned"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='CHECKS-4: every stepped tuple is interned UNPROJECTED before the target projects it (GCHK_PENDING never used), charging the tuples the projection drops'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3909."
SAB_REACH_POP="tests/core/product_check.c|\(\?:abc\(\?<=abc\)\|bcd\(\?<=bcd\)\|cde\(\?<=cde\)\|def\(\?<=def\)\|efg\(\?<=efg\)\|fgh\(\?<=fgh\)\|ghi\(\?<=ghi\)\|hij\(\?<=hij\)\)\*z|1"
SAB_COUNT=1
SAB_BEFORE='    *gchk = gchk_step(sc->pr, st->gchk, b);'
SAB_AFTER='    *gchk = gchk_step(sc->pr, st->gchk, b); *gchk = idtab_intern(&sc->pr->gchk, sc->pr->pend, sc->pr->npend); /* SABOTAGE S3909 */'
