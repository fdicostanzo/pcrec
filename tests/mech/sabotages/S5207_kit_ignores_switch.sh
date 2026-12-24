#!/usr/bin/env bash
# S5207 ([PAIR], R-60, lane pairprice) -- KIT IGNORES SWITCH.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is the detector: every switched row that names another search reads the priced one.
SAB_ID='S5207-kit_ignores_switch'
SAB_FILE='memfn/src/kit_pos.c'
SAB_SUITES='memfnreach'
SAB_DESC='the kit keeps the price under --memfn=no-pair-price: the switch is listed and does nothing on the kit'"'"'s side'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5207.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-pair-price -o "$REACH_TMP/o.c" --pattern '"'"'(ab|cd)e'"'"' && grep -qF '"'"'REQ_RUN "[6163][6264]65@0"'"'"' "$REACH_TMP/o.c" && echo REACH-PAIR-PRICE'
SAB_REACH_EXPECT='REACH-PAIR-PRICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return mf_search_price(s->opts);'
SAB_AFTER='    (void)s; return mf_search_price(NULL);   /* SABOTAGE S5207 */'
