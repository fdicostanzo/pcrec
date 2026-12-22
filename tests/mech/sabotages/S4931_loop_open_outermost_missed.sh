# S4931 -- K204 (lane loopctx, 2026-12-22): an open loop is not found when it is open.
#
# The redirect misses the outermost open loop, so the walk runs into it and tries to open it a second time; `clo_open`'s loop-nesting invariant refuses the pattern.
# Drilled by hand: `(?:a*)*b`, `((a*)*|b)*x` are refused with "internal error: DFA closure opened a loop outside the body of the loop on top of its open-loop stack".
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4931
SAB_ID="S4931-loop-open-outermost-missed"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_DESC="the closure does not see that the outermost open loop is open: the empty-iteration redirect is skipped and the walk opens the loop again, which the loop-nesting invariant refuses"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4931."
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "(?:a*)*b" && echo REACH-NESTED-LOOP'
SAB_REACH_EXPECT='REACH-NESTED-LOOP'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                lctx_top(cl->ctxs, ctx) == s) {'
SAB_AFTER='                lctx_top(cl->ctxs, ctx) == s && lctx_parent(cl->ctxs, ctx) != 0) {   /* SABOTAGE S4931 */'
