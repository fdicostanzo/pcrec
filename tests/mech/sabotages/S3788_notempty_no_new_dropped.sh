# S3788 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): the product-upcoming build kind's `notempty` column gives a build with an upcoming checker today's ZERO_AFTER rather than NO_NEW (r133 SEEDS-1): a tentative accept in the retry's start closure resolves to the very empty match the retry rejects.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3788
# Re-anchored (lane u2c1, BUILD-KIND-ROW): `notempty_adm[]` became the
# `notempty` column of `build_kinds`' product-upcoming row; same value planted.
SAB_ID="S3788-notempty-no-new-dropped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the product-upcoming build kind'\''s `notempty` column gives a build with an upcoming checker today'\''s ZERO_AFTER rather than NO_NEW (r133 SEEDS-1): a tentative accept in the retry'\''s start closure resolves to the very empty match the retry rejects'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3788."
SAB_REACH_POP="tests/core/product_check.c|\(\?=ab\)\|a|1"
SAB_COUNT=1
SAB_BEFORE='      ACC_NO_NEW,     true,  true  },'
SAB_AFTER='      ACC_ZERO_AFTER, true,  true  }, /* SABOTAGE S3788 */'
