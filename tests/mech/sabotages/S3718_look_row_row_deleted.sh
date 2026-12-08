# S3718 ([CHECKERS] U1, review r143 F4) -- THE ENGINE TABLE LOSES ITS
# `look-row` ROW (the DELETION plant of the lookaround's single VM_ONLY source).
#
# THE CLAIM (checkers.md §2.3): an A_LOOK's engines are its lowering row's
# mask column, read by `engine_answer_rows[]`' `look-row` and by nothing else.
# The `stamp` fallback reads the dispatching registry row's VM_ONLY, the SAME
# value, so before r143 deleting `look-row` moved no byte and no row saw it
# (coordinator plant V1: 14 compares, 0 differ): a tie, not a single source.
# The `stamp` row now REFUSES an A_LOOK, which is what makes `look-row` the one
# reader by mechanism.
#
# THE SABOTAGE deletes the `look-row` row. Every lookaround the `lookaround`
# row builds then reaches the `stamp` row and the compile fails loudly
# ("internal error: a lookaround reached the engine verdict's stamp row").
# REACH: `bar(?=baz)` is an A_LOOK on the VM today.
SAB_ID='S3718-look-row-row-deleted'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/lookahead.rxt'
SAB_DESC='engine_answer_rows loses its look-row row, so every A_LOOK falls to the stamp row (which reads the same VM_ONLY): the stamp row refuses it loudly'
SAB_DOC_FIGURE='review r143 F4 / lesson 2 (a single-source claim needs the deletion plant). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3718'
# re-aimed by u3s2 ([CHECKERS] U3 step 2, 2026-12-08): the probe means the VM path, so it carries the
# `product` row's deny (a default no-op until the flip; under a simulated flip the undenied probe misses)
SAB_REACH='"$PCREC" -fno-long-lookaround-dfa -p rx --features all -o "$REACH_TMP/o.c" --pattern "bar(?=baz)" && grep -qF "#define RX_ENGINE \"vm\"" "$REACH_TMP/o.c" && echo REACH-LOOK-VM'
SAB_REACH_EXPECT='REACH-LOOK-VM'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    { "look-row", ear_look,   ear_row },'
SAB_AFTER='    /* SABOTAGE S3718: the look-row row deleted */'
