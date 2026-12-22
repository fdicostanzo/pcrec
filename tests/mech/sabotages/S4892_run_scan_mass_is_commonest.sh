#!/usr/bin/env bash
# S4892 ([FACTS-POSMASS], lane posmass) -- the run choice's rarity row prices a run by its commonest position. Answer-invisible (either run is necessary). Detector: tests/codegen/run_facts_checks.sh [facts-tie-min].
SAB_ID='S4892-run_scan_mass_is_commonest'
SAB_FILE='src/facts/req.c'
SAB_SUITES='facts'
SAB_DESC='rn_scan_mass answers the mass of a run'"'"'s COMMONEST position, not its rarest, so of two runs of equal information the wrong one is kept (ze.th stamps th); every answer is still correct'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4892.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "ze.th" && grep -q "^#define RX_REQ_RUN \"7a65" "$REACH_TMP/o.c" && echo REACH-RUN-RAREST'
SAB_REACH_EXPECT='REACH-RUN-RAREST'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (i == 0 || m < lo) lo = m;'
SAB_AFTER='        if (i == 0 || m > lo) lo = m;   /* SABOTAGE S4892 */'
