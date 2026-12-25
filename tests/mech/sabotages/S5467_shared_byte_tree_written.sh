# S5467 (K260, r369 F1) -- a pass after the lowering writes to a byte tree that
# several classes share. The write changes nothing else (no reader of a byte
# tree's nodes looks at the bit), so only pcrec_lower_shared_check can see it.
SAB_ID='S5467-shared_byte_tree_written'
SAB_FILE='src/facts/req.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/utf8/wide_share.rxt'
SAB_DESC='rb_wide_val sets a bit in the byte tree it is given: a shared tree is written after it was built, and the compile ends in the internal error'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5467.'
SAB_REACH='"$PCREC" -e utf8 -p rx -o "$REACH_TMP/o.c" --pattern "\\x{e9}\\x{e9}" && grep -o "^#define RX_REQ_RUN \"c3a9c3a9@3\"" "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='#define RX_REQ_RUN "c3a9c3a9@3"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!*c) {
        RbVal *v = *c ='
SAB_AFTER='    ((Ast *)alt)->edge |= 1;   /* SABOTAGE S5467 */
    if (!*c) {
        RbVal *v = *c ='
