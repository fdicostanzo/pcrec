#!/usr/bin/env bash
# S4893 ([FACTS-POSMASS], lane posmass) -- the backward edges miss a chain's exit, so liveness stops at every chain. Detector: tests/kitproof cases.tsv's `\d{4}` verdict row.
SAB_ID='S4893-liveness_drops_chain_exit'
SAB_FILE='src/gen/known.c'
SAB_SUITES='kitproof'
SAB_DESC='kn_preds omits a scan chain'"'"'s edge to its exit, so no state before a chain is live and the cover declines every counted class (\d{4}: entry-const instead of cover)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4893.'
SAB_REACH='"$PCREC" --features all --emit-facts --pattern "[0-9]{4}" | grep -q "^byte	cover	4" && echo REACH-CHAIN-COVER'
SAB_REACH_EXPECT='REACH-CHAIN-COVER'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='st->scan_span != 0 ? st->scan_next : -1;'
SAB_AFTER='-1;   /* SABOTAGE S4893 */'
