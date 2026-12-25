#!/usr/bin/env bash
# S5202 ([PAIR], R-60, lane pairprice) -- RUN NEXT UNPRICED.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is a detector: the pattern is refused, a position ranked twice. That is the
# kit's own guard and not a value; tests/memfn/mass_check.c (arm memfnfinder)
# compares the walk's order itself (review r313 F7).
SAB_ID='S5202-run_next_unpriced'
SAB_FILE='memfn/src/presence.c'
SAB_SUITES='memfnreach memfnfinder'
SAB_DESC='the run decision prices the member it walks on from by its summed rate alone, so a position is ranked twice and the compile is refused (`et(?i:z)[^c]*j`)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5202.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'et(?i:z)[^c]*j'"'"' && grep -qF '"'"'REQ_RUN "65745a@2/ffffdf"'"'"' "$REACH_TMP/o.c" && echo REACH-PAIR-PRICE'
SAB_REACH_EXPECT='REACH-PAIR-PRICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='kit_find_cost(rate, at(src, after->scan, buf), o.price) };'
SAB_AFTER='kit_mass(rate, at(src, after->scan, buf), 1, KIT_MASS_SUM) };   /* SABOTAGE S5202 */'
