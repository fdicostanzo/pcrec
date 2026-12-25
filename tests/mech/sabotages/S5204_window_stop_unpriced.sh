#!/usr/bin/env bash
# S5204 ([PAIR], R-60, lane pairprice) -- WINDOW STOP UNPRICED.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is the detector: no memchr for e is written.
SAB_ID='S5204-window_stop_unpriced'
SAB_FILE='memfn/src/window_cands.c'
SAB_SUITES='memfnreach'
SAB_DESC='the window search'"'"'s stop is picked by summed rate alone, so `[0-9]e` walks to a digit and not to an e'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5204.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'[0-9]e'"'"' && grep -qF '"'"', 101, '"'"' "$REACH_TMP/o.c" && echo REACH-PAIR-PRICE'
SAB_REACH_EXPECT='REACH-PAIR-PRICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        p->cost = kit_find_cost(rate, p->set, price);'
SAB_AFTER='        (void)price; p->cost = kit_mass(rate, p->set, 1, KIT_MASS_SUM);   /* SABOTAGE S5204 */'
