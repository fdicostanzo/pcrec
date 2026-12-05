#!/usr/bin/env bash
# S4256 -- [CHECKERS] U2e-2 (i) (lane u2e2b6, 2026-12-05): the `scan-head` decline site's DELETION plant: `dfa_seed_can_be_scan_head`'s `scan-head` reader removed: a primed seed is not treated as a possible scan-edge head
# Detector: tests/lookaround/run_product_emit.sh's DECLINE section (one libpcre2 cell per decline site, under the lever).
# The structural census (start_readers_check.py) stays GREEN on this plant: the site is still NAMED, only its read is gone,
# so the answer cell is the net (checkers.md (i), r164 R-14).
# ACTUAL red cell on the plant (lane u2e2b6, a planted harness through the DECLINE cells): `(?<=ab)x{8}` `_match` on `abxxxxxxxx` from 2: got - (nomatch), libpcre2 ANCHORED 2,10 (end 10). DELTA: the anchored machine's seeded-onto-a-head jump and its label (2 lines)
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4256
SAB_ID='S4256-scan-head-decline-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the scan-head decline site deleted: `dfa_seed_can_be_scan_head`s `scan-head` reader removed: a primed seed is not treated as a possible scan-edge head'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4256.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<=ab)x{8}" && grep -qF "goto rx_anchored_scan_edge" r.c && echo REACH-SCAN-HEAD'
SAB_REACH_EXPECT='REACH-SCAN-HEAD'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_dfa_site_declines(d, PCREC_DSITE_SCAN_HEAD)) return true;'
SAB_AFTER='    if (0) return true;   /* SABOTAGE S4256 */'
