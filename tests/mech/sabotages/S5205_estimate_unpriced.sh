#!/usr/bin/env bash
# S5205 ([PAIR], R-60, lane pairprice) -- ESTIMATE UNPRICED.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is the detector: REQ_BYTE reads 121 as emitted.
SAB_ID='S5205-estimate_unpriced'
SAB_FILE='src/core/findings.c'
SAB_SUITES='memfnreach'
SAB_DESC='pcrec'"'"'s own estimate of the pick reads summed rates alone and parts from the kit'"'"'s (`e(?i:t)(\d+)y`)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5205.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'e(?i:t)(\d+)y'"'"' && grep -qF '"'"'REQ_BYTE "101"'"'"' "$REACH_TMP/o.c" && echo REACH-PAIR-PRICE'
SAB_REACH_EXPECT='REACH-PAIR-PRICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return (uint32_t)(k > 1 ? m * (1u + (unsigned)(k - 1) * (unsigned)(price - 1)) : m);'
SAB_AFTER='    (void)price; return (uint32_t)m;   /* SABOTAGE S5205 */'
