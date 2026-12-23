#!/usr/bin/env bash
# S5237 ([PAIR], R-60, lane pairfix; review r313 F6) -- THREE MEMBERS PRICED AS TWO.
# No answer moves: tests/litscan/pair_price.py (arm memfnreach; tuning.md §2.60)
# is the detector: `[jqz]vve\d*X` reads REQ_BYTE 88.
SAB_ID='S5237-estimate_three_as_two'
SAB_FILE='src/core/findings.c'
SAB_SUITES='memfnreach'
SAB_DESC='pcrec'"'"'s own estimate counts three members or more as two searches and parts from the kit, which counts each member'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5237.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'[jqz]vve\d*X'"'"' && grep -qF '"'"'REQ_BYTE "118"'"'"' "$REACH_TMP/o.c" && echo REACH-THREE'
SAB_REACH_EXPECT='REACH-THREE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return (uint32_t)(k > 1 ? m * (1u + (unsigned)(k - 1) * (unsigned)(price - 1)) : m);'
SAB_AFTER='    return (uint32_t)(k > 1 ? m * (unsigned)price : m);   /* SABOTAGE S5237 */'
