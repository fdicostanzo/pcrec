# S3686 ([GRAPH-FORM] U1) -- THE `lookaround` ROW'S ACTION DOES NOT WRITE `row`.
#
# THE CLAIM (graph_form.md §2.1: "every row builds its node and writes `row`";
# §2.4's row-writer plant): every A_LOOK carries the lowering row that built
# it, and its readers (the machine builder's erase, the engine verdict's
# `look-row`, the reach column) read only that.
#
# THE SABOTAGE skips the write. Every lookaround then fails loudly (the engine
# verdict reads a NULL row; the machine builder's internal error), never a
# silent answer. REACH: any lookaround compiles today.
SAB_ID='S3686-look-row-writer-skipped'
SAB_FILE='src/parse/ctxnode.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/lookahead.rxt'
SAB_DESC='the lowering row'"'"'s LOOK action builds the A_LOOK without writing u.look.row, so every lookaround fails at its first reader'
SAB_DOC_FIGURE='graph_form.md §2.4 (the row-writer plant). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3686'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "(?=ab)" && echo REACH-LOOK-BUILT'
SAB_REACH_EXPECT='REACH-LOOK-BUILT'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    a->u.look.row     = r;'
SAB_AFTER='    /* SABOTAGE S3686: the row is not written */'
