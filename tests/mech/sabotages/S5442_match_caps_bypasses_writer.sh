# S5442 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- the anchored _match_caps writes group 0 by itself instead of through the one success writer, so the groups above 0 keep what the caller's array held.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5442-match-caps-bypasses-writer"
SAB_FILE="src/gen/emit_comb.c"
SAB_SUITES="fixedcaps"
SAB_DESC='the anchored _match_caps writes group 0 by itself instead of through the one success writer, so the groups above 0 keep what the caller'"'"'s array held'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5442."
SAB_REACH='"$PCREC" --features all --engine=dfa -p rx -o - --pattern "foo(bar)" | grep "^#define RX_NCAPS [23]" >/dev/null && echo REACH-GROUP-ON-DFA'
SAB_REACH_EXPECT="REACH-GROUP-ON-DFA"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_emit_dfa_success(cx, c, &(PcrecSuccess){
        .spans = "capture_spans_out", .guard = PCREC_SUCC_GUARD_BLOCK,
        .fill = PCREC_SUCC_FILL_ALWAYS, .start = "ctx->pos",
        .end = "ctx->pos + rx_len", .ret = "rx_len", .ind = "    ",
        .subject = "ctx->subject", .length = "ctx->len" });
'
SAB_AFTER='    pcrec_sb_puts(c, "    if (capture_spans_out) { capture_spans_out[0][0] = (ptrdiff_t)ctx->pos; "
                     "capture_spans_out[0][1] = (ptrdiff_t)ctx->pos + rx_len; }\n"
                     "    return rx_len;\n");   /* SABOTAGE S5442 */
'
