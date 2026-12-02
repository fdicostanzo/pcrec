# S3688 ([GRAPH-FORM] U1) -- THE ENGINE TABLE'S `look-row` IGNORES THE LOWERING
# ROW'S MASK.
#
# THE CLAIM (graph_form.md §2.3): an A_LOOK's engine answer is its lowering row's
# mask column, read by `look-row` and by nothing else; the walk no longer reads
# the stamp's `engines` for A_LOOK. So a `look-row` that answers anything else
# is visible on the DEFAULT engine.
#
# THE SABOTAGE makes `look-row` answer ANY. Witness: `bar(?=baz)` on "barx" is
# nomatch; planted, the lookaround is erased on the DFA and it answers 0 3.
SAB_ID='S3688-look-row-ignores-its-column'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='harness lookaround'
SAB_HARNESS_TARGET='tests/lookaround'
SAB_DESC='engine_answer_rows'"'"' look-row answers ANY instead of the node'"'"'s lowering-row mask, so a lookaround reaches the DFA erased'
SAB_DOC_FIGURE='graph_form.md §2.3/§2.4 (the look-row plant, r129 READYU1-6): bar(?=baz) on barx nomatch -> match 0 3. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3688'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "bar(?=baz)" && grep -qF "#define RX_ENGINE \"vm\"" "$REACH_TMP/o.c" && echo REACH-LOOK-VM'
SAB_REACH_EXPECT='REACH-LOOK-VM'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='static unsigned ear_row(Ctx *cx, const Ast *a) { return pcrec_look_row_of(cx, a)->mask; }'
SAB_AFTER='static unsigned ear_row(Ctx *cx, const Ast *a) { (void)cx; (void)a; return ENGM_DFA | ENGM_VM; }   /* SABOTAGE S3688 */'
