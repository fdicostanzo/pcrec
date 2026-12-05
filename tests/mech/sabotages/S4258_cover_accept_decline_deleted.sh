#!/usr/bin/env bash
# S4258 -- [CHECKERS] U2e-2 (i) (lane u2e2b6, 2026-12-05): the `cover-accept` decline site's DELETION plant: `cc_unmarked`'s `cover-accept` reader removed: the cover walk's depth taken as the match end on a distance machine
# Detector: tests/lookaround/run_product_emit.sh's DECLINE section (one libpcre2 cell per decline site, under the lever).
# The structural census (start_readers_check.py) stays GREEN on this plant: the site is still NAMED, only its read is gone,
# so the answer cell is the net (checkers.md (i), r164 R-14).
# ACTUAL red cell on the plant (lane u2e2b6, a planted harness through the DECLINE cells): `a(?=bc)b?` on `aabc` from 0: got 1,4, libpcre2 1,3. DELTA: RX_DFA_SCAN -> "cover", RX_DFA_START -> "attempt-start" (167 lines)
# r175 CHECKS-4 ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), prodemit: the DECLINE cell above AND product_value.rxt `passed 47 failed 12` under the levers.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4258
SAB_ID='S4258-cover-accept-decline-deleted'
SAB_FILE='src/gen/known.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the cover-accept decline site deleted: `cc_unmarked`s `cover-accept` reader removed: the cover walks depth taken as the match end on a distance machine'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4258.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "a(?=bc)b?" && grep -qF "RX_DFA_START \"reverse-pass\"" r.c && echo REACH-COVER-ACCEPT'
SAB_REACH_EXPECT='REACH-COVER-ACCEPT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_dfa_site_declines(st->d, PCREC_DSITE_COVER_ACCEPT)) {'
SAB_AFTER='    if (0) {   /* SABOTAGE S4258 */'
