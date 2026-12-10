# S3686 ([CHECKERS] U1) -- THE `lookaround` ROW'S ACTION DOES NOT WRITE `row`.
#
# THE CLAIM (checkers.md §2.1: "every row builds its node and writes `row`";
# §2.4's row-writer plant): every A_LOOK carries the lowering row that built
# it, and its readers (the machine builder's erase, the engine verdict's
# `look-row`, the reach column) read only that.
#
# THE SABOTAGE skips the write. Every lookaround the row builds then fails
# loudly at the FIRST reader in pass order, the reach raise right after the
# write, through `pcrec_look_row_of`'s internal error ("a lookaround's lowering
# row was read from a node that has none"), never a silent answer and never a
# NULL read (review r143 F2). REACH: any lookaround compiles today.
SAB_ID='S3686-look-row-writer-skipped'
SAB_FILE='src/parse/ctxnode.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/lookahead.rxt'
SAB_DESC='the lowering row'"'"'s LOOK action builds the A_LOOK without writing u.look.row, so every lookaround fails at its first reader (the reach raise) with pcrec_look_row_of'"'"'s internal error'
SAB_DOC_FIGURE='checkers.md §2.4 (the row-writer plant). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3686'
# re-aimed by u3s2 ([CHECKERS] U3 step 2, 2026-12-08): the probe means the VM path, so it carries the
# `product` row's deny (a default no-op until the flip; under a simulated flip the undenied probe misses)
SAB_REACH='"$PCREC" -fno-long-lookaround-dfa -p rx --features all -o "$REACH_TMP/o.c" --pattern "(?=ab)" && grep -qF "#define RX_ENGINE \"vm\"" "$REACH_TMP/o.c" && echo REACH-LOOK-BUILT'
SAB_REACH_EXPECT='REACH-LOOK-BUILT'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    a->u.look.row     = r;'
SAB_AFTER='    /* SABOTAGE S3686: the row is not written */'
