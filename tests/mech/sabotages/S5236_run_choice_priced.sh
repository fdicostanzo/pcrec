#!/usr/bin/env bash
# S5236 ([PAIR], R-60, lane pairfix; review r313 F1) -- RUN CHOICE PRICED.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md
# §2.28¶4, §2.60¶2) is the detector: `(?i:z)ee.*qq(?i:e)` states the run `qqe`,
# and ` *(?i:g)e +(?i:e)c(?:(\w+)\1)?` is quadratic on spaces then `ecx`.
SAB_ID='S5236-run_choice_priced'
SAB_FILE='src/facts/req.c'
SAB_SUITES='memfnreach'
SAB_DESC='the choice of WHICH run is stated asks what a search costs instead of the summed rate, so a run whose find hands its position on can be given up for one that cannot'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5236.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'(?i:z)ee.*qq(?i:e)'"'"' && grep -qF '"'"'REQ_RUN "5a6565@0/dfffff"'"'"' "$REACH_TMP/o.c" && echo REACH-RUN-CHOICE'
SAB_REACH_EXPECT='REACH-RUN-CHOICE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_find_pos_mass(w->rate, p, 1), pcrec_req_info(p) };'
SAB_AFTER='pcrec_find_pos_mass(w->rate, p, pcrec_pair_price(w->cx)), pcrec_req_info(p) };   /* SABOTAGE S5236 */'
