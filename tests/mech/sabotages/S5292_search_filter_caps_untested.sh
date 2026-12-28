# S5292 (K243's class, lane compmatch) -- S5291's twin in `_match_caps`: the
# search-filter form delivers the captures of a match that begins further on.
SAB_ID="S5292-search-filter-caps-untested"
SAB_FILE="src/gen/emit_comb.c"
SAB_SUITES="matchhere"
SAB_DESC="the search-filter form of <prefix>_match_caps delivers the search's match without testing that it begins at ctx->pos"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5292."
SAB_REACH='"$PCREC" -p rx --features all -o - --pattern "ab(?m:a\$)|\\G(?m:a\$)" | grep -o "RX_DFA_MATCH .*"'
SAB_REACH_EXPECT='RX_DFA_MATCH "search-filter"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "(ctx->subject, ctx->len, ctx->pos, capture_spans);\n"
        "    if (found < 0) return (ptrdiff_t)found;\n"
        "    if (found != 1 || (size_t)capture_spans[0][0] != ctx->pos) return -1;\n"'
SAB_AFTER='    pcrec_sb_printf(c, "(ctx->subject, ctx->len, ctx->pos, capture_spans);\n"
        "    if (found < 0) return (ptrdiff_t)found;\n"
        "    if (found != 1) return -1;\n"   /* SABOTAGE S5292 */'
