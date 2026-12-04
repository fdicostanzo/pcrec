# S3854 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): the arena-top row releases nothing: a declined optional build's arena memory is held to the end of the attempt (r160 F-14's defect; measured ~185-236 MB on the k = 20/26 optional rows).
#
# Witness: tests/core/product_check.c's optional decline rows (the arena held across
# the declined build, OPT_ARENA_MAX_GROWTH) and tests/core/scope_check.c's
# frame drill (4) (core).
# Reach (r163 R-4): the code anchor AND the two witness rows (k = 26, k = 20).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3854
SAB_ID="S3854-arena-top-not-released"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the arena-top row'\''s unwind releases no block: a DECLINE landing keeps the declined build'\''s arena'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3854."
SAB_REACH_POP="tests/core/product_check.c|opt_arena_grew <= OPT_ARENA_MAX_GROWTH|1
tests/core/product_check.c|a\{26\}b\)\|\)a.,.*CK_OPTDECLINE|1
tests/core/product_check.c|a\{20\}b\)\|\)a.,.*CK_OPTDECLINE|1"
SAB_COUNT=1
SAB_BEFORE='    pcrec_arena_release_to(&cx->arena, (ABlock *)m.a, m.b);
'
SAB_AFTER='    (void)cx; (void)m; /* SABOTAGE S3854: nothing released */
'
