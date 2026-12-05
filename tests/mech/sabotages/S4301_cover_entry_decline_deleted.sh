#!/usr/bin/env bash
# S4301 -- [CHECKERS] U2e-2 (i) r175 GENERAL-1 (lane u2e2b6fix, 2026-12-05): the `cover-entry` decline site's DELETION plant (the coordinator's VCOVENT edit): `cc_entry`'s `cover-entry` reader removed: the cover walk enters from one row of `s1u[]` on a primed machine whose row 0 is LIVE (a negative lookbehind)
# Detector: tests/lookaround/run_product_emit.sh's DECLINE cells `(?<!xy)a` on `xya` from 0 (`-`) and `(?<!ab)c` on `abc` from 0 (`-`), and product_prime.rxt's `(?<!ab)c` block under the levers.
# ACTUAL red cells: filled from the plant run (lane report, "Cover-entry").
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4301
SAB_ID='S4301-cover-entry-decline-deleted'
SAB_FILE='src/gen/known.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the cover-entry decline site deleted: `cc_entry`s reader removed: the cover walk enters from one `s1u` row on a primed machine'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4301.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<!xy)a" && grep -qF "RX_DFA_SCAN \"unanchored\"" r.c && echo REACH-COVER-ENTRY'
SAB_REACH_EXPECT='REACH-COVER-ENTRY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_dfa_site_declines(d, PCREC_DSITE_COVER_ENTRY)) {'
SAB_AFTER='    if (0) {   /* SABOTAGE S4301 */'
