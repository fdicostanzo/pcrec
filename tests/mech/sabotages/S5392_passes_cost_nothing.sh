#!/usr/bin/env bash
# S5392 (D221 addendum 3, lane pairland) -- PASSING OVER THE TEXT IS FREE.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach) and the PRICE rows of tests/memfn/mass_check.c (memfnfinder) detect it. With rare bytes the passes decide, not the hits.
SAB_ID='S5392-passes_cost_nothing'
SAB_FILE='memfn/src/kit_pos.c'
SAB_SUITES='memfnreach memfnfinder'
SAB_DESC='the cost of passing over the text (0.041 cycles a byte a search) is left out of the price, so a very rare pair is taken over a rare single byte'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5392.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'a[\18]b'"'"' && grep -qF '"'"'REQ_BYTE "98"'"'"' "$REACH_TMP/o.c" && echo REACH-STREAM'
SAB_REACH_EXPECT='REACH-STREAM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    PRICE_STREAM   = 410000, '
SAB_AFTER='    PRICE_STREAM   = 0,    /* SABOTAGE S5392 */'
