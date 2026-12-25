#!/usr/bin/env bash
# S5206 ([PAIR], R-60, lane pairprice) -- ESTIMATE IGNORES SWITCH.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is the detector: REQ_BYTE reads 101 under the switch.
SAB_ID='S5206-estimate_ignores_switch'
SAB_FILE='src/gen/memfn_sites.c'
SAB_SUITES='memfnreach'
SAB_DESC='pcrec'"'"'s own estimate keeps the price under --memfn=no-pair-price, so the denied artifact is not the one before the rule'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5206.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-pair-price -o "$REACH_TMP/o.c" --pattern '"'"'e(?i:t)(\d+)y'"'"' && grep -qF '"'"'REQ_BYTE "121"'"'"' "$REACH_TMP/o.c" && echo REACH-PAIR-PRICE'
SAB_REACH_EXPECT='REACH-PAIR-PRICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cx->search_price = mf_search_price(cx->opt->memfn);'
SAB_AFTER='    cx->search_price = mf_search_price(NULL);   /* SABOTAGE S5206 */'
