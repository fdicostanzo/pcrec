# S4021 -- [CHECKERS] r170 CHECKSNEW-2 (lane u2e2b1fix, 2026-12-04): the one harness read of the VALUE lever `measures=` removed, its row left
#
# Witness: tests/core/ (harness_levers_check.py's dead-lever arm for VALUE
# rows: `dead lever: VALUE row MEASURES ... read through no harness
# pointer`). Before r170 this plant was GREEN: the arm grepped a bare
# `->measures` over src/, which seven unrelated readers (measures.c,
# rxt_source.c) satisfied. S3994 is the BIT arm's twin.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4021
SAB_ID="S4021-lever-measures-unread"
SAB_FILE="src/gen/memfn_sites.c"
SAB_SUITES="core"
SAB_DESC='the harness read of `measures` (the lever set handed to the kit) removed, its lever row left (the VALUE dead-lever arm)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4021."
SAB_REACH_POP='tests/core/run_core_tests.sh|harness_levers_check[.]py|1'
SAB_COUNT=1
SAB_BEFORE='                   : in && in->harness && in->harness->measures ? in->harness->measures
'
SAB_AFTER='                   /* SABOTAGE S4021: the measures lever is read nowhere */
'
