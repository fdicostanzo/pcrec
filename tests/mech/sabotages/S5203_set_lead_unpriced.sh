#!/usr/bin/env bash
# S5203 ([PAIR], R-60, lane pairprice) -- SET LEAD UNPRICED.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is the detector: no memchr for j stands before the run's search.
SAB_ID='S5203-set_lead_unpriced'
SAB_FILE='memfn/src/presence.c'
SAB_SUITES='memfnreach'
SAB_DESC='the compare that lets the rarest needed byte lead the run reads summed rates alone, so a pair as rare as the byte is searched for first (`at (?i:z)[^c]*j` under --memfn=no-lone-byte)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5203.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-lone-byte -o "$REACH_TMP/o.c" --pattern '"'"'at (?i:z)[^c]*j'"'"' && grep -qF '"'"'memchr(subject + search_from, 106,'"'"' "$REACH_TMP/o.c" && echo REACH-PAIR-PRICE'
SAB_REACH_EXPECT='REACH-PAIR-PRICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    int price = kit_find_price(s);'
SAB_AFTER='    int price = 1;   /* SABOTAGE S5203 */'
