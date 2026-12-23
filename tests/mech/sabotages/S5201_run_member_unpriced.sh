#!/usr/bin/env bash
# S5201 ([PAIR], R-60, lane pairprice) -- RUN MEMBER UNPRICED.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is the detector: the run's scan position reads @0.
SAB_ID='S5201-run_member_unpriced'
SAB_FILE='memfn/src/kit_pos.c'
SAB_SUITES='memfnreach'
SAB_DESC='the kit'"'"'s run member compares positions by their summed rate alone, so `(ab|cd)e` searches for the pair again'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5201.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'(ab|cd)e'"'"' && grep -qF '"'"'REQ_RUN "[6163][6264]65@2"'"'"' "$REACH_TMP/o.c" && echo REACH-PAIR-PRICE'
SAB_REACH_EXPECT='REACH-PAIR-PRICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kit_pick c = { (int)j, (int32_t)j, kit_find_cost(rate, set, price) };'
SAB_AFTER='        kit_pick c = { (int)j, (int32_t)j, kit_mass(rate, set, 1, KIT_MASS_SUM) };   /* SABOTAGE S5201 */'
