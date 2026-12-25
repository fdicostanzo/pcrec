#!/usr/bin/env bash
# S5391 (D221 addendum 3, lane pairland) -- A HIT OF A PAIR COSTS TWO OF A BYTE.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach) and the PRICE rows of tests/memfn/mass_check.c (memfnfinder) detect it. It is the price before D221 addendum 3.
SAB_ID='S5391-pair_hit_counts_double'
SAB_FILE='memfn/src/kit_pos.c'
SAB_SUITES='memfnreach memfnfinder'
SAB_DESC='a hit of a two-byte search is priced at twice a one-byte search'"'"'s (39.8 cycles, not 24.8), so a pair counts double again and `(?i)ab(?-i:c)` is searched by its commoner `c`'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5391.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'(?i)ab(?-i:c)'"'"' && grep -qF '"'"'REQ_RUN "414263@1/dfdfff"'"'"' "$REACH_TMP/o.c" && echo REACH-HIT-MORE'
SAB_REACH_EXPECT='REACH-HIT-MORE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    PRICE_HIT_MORE = 248 '
SAB_AFTER='    PRICE_HIT_MORE = 398    /* SABOTAGE S5391 */'
