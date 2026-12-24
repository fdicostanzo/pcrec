# S5289 -- lane notknownfix, 2026-12-23. review r324 F4: a compile that had no memory to read a file says only that memory ran out.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5289
SAB_ID="S5289-nomem-drops-the-path"
SAB_FILE="src/core/arena.c"
SAB_SUITES="resource"
SAB_DESC='a file call that failed for want of memory refuses the compile without the path it had in hand'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5289."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_compile with an analysis file", w10_compile|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (a->cx && said) pcrec_ctx_unread(pcrec_err_chan(a->cx), why, said);'
SAB_AFTER='    if (a->cx && said && why != ENOMEM) pcrec_ctx_unread(pcrec_err_chan(a->cx), why, said);   /* SABOTAGE S5289 */'
