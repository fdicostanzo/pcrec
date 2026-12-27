# S5291 (K243's class, lane compmatch) -- THE SEARCH-FILTER `_match` DOES NOT TEST
# WHERE THE MATCH BEGAN: the sibling site of K243, the entry that answers
# "here" by calling the whole search. `(?m)(?:^|b)a$` (under -fno-one-pass-caret)
# on "xxba" then answers 2
# at position 0. The three-spellings question reads it too (`_match_caps`
# still tests).
SAB_ID="S5291-search-filter-match-untested"
SAB_FILE="src/gen/emit_comb.c"
SAB_SUITES="matchhere"
SAB_DESC="the search-filter form of <prefix>_match returns the search's match without testing that it begins at ctx->pos"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5291."
SAB_REACH='"$PCREC" -p rx --features all -o - --pattern "ab(?m:a\$)|\\G(?m:a\$)" | grep -o "RX_DFA_MATCH .*"'
SAB_REACH_EXPECT='RX_DFA_MATCH "search-filter"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_puts(c, "(ctx->subject, ctx->len, ctx->pos, capture_spans);\n"
        "    if (found < 0) return (ptrdiff_t)found;\n"
        "    if (found != 1 || (size_t)capture_spans[0][0] != ctx->pos) return -1;\n"'
SAB_AFTER='    pcrec_sb_puts(c, "(ctx->subject, ctx->len, ctx->pos, capture_spans);\n"
        "    if (found < 0) return (ptrdiff_t)found;\n"
        "    if (found != 1) return -1;\n"   /* SABOTAGE S5291 */'
