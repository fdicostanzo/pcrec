#!/usr/bin/env bash
# S4301 -- [CHECKERS] U2e-2 (i) r175 GENERAL-1 (lane u2e2b6fix, 2026-12-05): the `cover-entry` decline site's DELETION plant (the coordinator's VCOVENT edit): `cc_entry`'s `cover-entry` reader removed: the cover walk enters from one row of `s1u[]` on a primed machine whose row 0 is LIVE (a negative lookbehind)
# Detector: tests/lookaround/run_product_emit.sh's DECLINE cells `(?<!xy)a` on `xya` from 0 (`-`) and `(?<!ab)c` on `abc` from 0 (`-`), and product_prime.rxt's `(?<!ab)c` block under the levers.
# ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), prodemit 7 FAIL lines: DECLINE `(?<!xy)a` from 0 got 2,3 (libpcre2 -) and `(?<!ab)c` from 0
# got 2,3 (libpcre2 -); product_prime.rxt `passed 76 failed 4` under the levers; and three route moves on other rows:
# DECLINE_REACH `a(?:cc?(?<=xac)|)` takes "attempt-start" (that list deleted by lane landproof, 2026-12-07), EDGE_FOLDS `c|\z\w+(?<=[^a]b)` no longer folds (12 of 13
# product_edge blocks reach the edge table; 3 of 4 folds).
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
