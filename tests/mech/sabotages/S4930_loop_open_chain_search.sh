# S4930 -- K204 (lane loopctx, 2026-12-22): the open-loop stack is searched again.
#
# The redirect asks the whole chain for the loop instead of the stack top (`lctx_top`). Answers and bytes are unchanged (by the proof in `lctx_top`), so only a count of work can see it.
# Drilled by hand: Section 1g `nest` 25 reads 4,028,070 chain cells for 519,301 states walked (673,039 unplanted).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4930
SAB_ID="S4930-loop-open-chain-search"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_DESC="the closure searches the whole open-loop chain at every loop state again instead of reading the stack top, so a build's time grows with the nesting depth times its walk (K204)"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4930."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_case nest |1"
SAB_COUNT=1
SAB_BEFORE='                lctx_top(cl->ctxs, ctx) == s) {'
SAB_AFTER='                ({ int c_ = ctx; while (c_ > 0 && lctx_cell(cl->ctxs, c_, LCTX_LOOP) != s) c_ = lctx_parent(cl->ctxs, c_); c_ > 0; })) {   /* SABOTAGE S4930 */'
