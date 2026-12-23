# S5265 (K168, lane lbcount) -- A NESTED ONE-CHARACTER LOOKBEHIND IS NOT
# COUNTED. It is a context node, which raises LB itself only when it is
# outermost; nested, the judging walk counts it. The plant drops that count,
# so (?<=(?<=b))x has rx_VALID_LB 0 where libpcre2's MAXLOOKBEHIND is 1.
# Detector: tests/lookaround/vlb_accept.py's K168 cells.
SAB_ID="S5265-lb-nested-ctx-not-counted"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround"
SAB_DESC='a one-character lookbehind nested in a zero-width lookbehind no longer raises rx_VALID_LB'
SAB_DOC_FIGURE='HAND-MEASURED by lane lbcount 2026-12-23 (the plant applied to a tree copy): vlb_accept.py bad=2 (clean 0).'
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(?<=(?<=b))x" | grep -o "define rx_VALID_LB [0-9]*"'
SAB_REACH_EXPECT='define rx_VALID_LB 1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    else if (a->k == A_CTX && a->u.ctx.lookbehind)'
SAB_AFTER='    else if (false)   /* SABOTAGE S5265 */'
