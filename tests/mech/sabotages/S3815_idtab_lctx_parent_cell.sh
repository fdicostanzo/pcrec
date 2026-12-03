# S3815 -- [GRAPH-FORM] U2c-1 INTERN-FAMILY (lane u2c1, 2026-12-03; graph_form.md's carried row INTERN-FAMILY, r153): the open-loop contexts, now an `IdTab` of (parent, loop) tuples, read the wrong CELL for a context's parent: `lctx_parent` returns the loop cell, so a redirect that pops to the enclosing context lands on an unrelated context id.
#
# Plant: the one interned-tuple table's `lctx` accessor reads LCTX_LOOP where it means LCTX_PARENT.
# Detector: the corpus (`harness`): every pattern whose closure redirects out of a nested open loop
# (tests/base/k18_*.rxt's nullable nests, `(?:(?:a*)*)*b`) refuses with clo_walk's "open loop that is
# not the walk's open-loop-context stack top" invariant (drilled on lane u2c1's tree: that diagnostic
# on `(?:(?:a*)*)*b` and `((a*)*|b)*x`).
SAB_ID="S3815-idtab-lctx-parent-cell"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_DESC='the open-loop context table (an IdTab of (parent, loop) tuples) answers a context'\''s parent with its loop cell: a redirect pops to an unrelated context and the closure refuses on its stack-top invariant'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3815."
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "(?:(?:a*)*)*b" && echo REACH-NESTED-REDIRECT'
SAB_REACH_EXPECT='REACH-NESTED-REDIRECT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return idtab_at(t, ctx)[LCTX_PARENT];'
SAB_AFTER='    return idtab_at(t, ctx)[LCTX_LOOP];   /* SABOTAGE S3815 */'
