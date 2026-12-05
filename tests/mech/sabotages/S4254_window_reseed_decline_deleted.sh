#!/usr/bin/env bash
# S4254 -- [CHECKERS] U2e-2 (i) (lane u2e2b6, 2026-12-05): the `window-reseed` decline site's DELETION plant: `pf_window_of`'s `window-reseed` reader replaced by `true`: the window family re-seeds on a primed machine
# Detector: tests/lookaround/run_product_emit.sh's DECLINE section (one libpcre2 cell per decline site, under the lever).
# The structural census (start_readers_check.py) stays GREEN on this plant: the site is still NAMED, only its read is gone,
# so the answer cell is the net (checkers.md (i), r164 R-14).
# ACTUAL red cell on the plant (lane u2e2b6, a planted harness through the DECLINE cells): the DECLINE section's `(?<=ab)c[de]f` cell (and `(?<=ab)x{8}`'s) FAIL TO COMPILE: "internal error: the window family's reply sets RE-SEED (path reseed) and NEXT took `memchr`, which does not re-seed" (a second guard behind the reader, checkers.md (i): red as a COMPILE failure, not an answer)
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4254
SAB_ID='S4254-window-reseed-decline-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the window-reseed decline site deleted: `pf_window_of`s `window-reseed` reader replaced by `true`: the window family re-seeds on a primed machine'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4254.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<=ab)c[de]f" && grep -qF "RX_ENGINE \"dfa\"" r.c && echo REACH-WINDOW-RESEED'
SAB_REACH_EXPECT='REACH-WINDOW-RESEED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                  !pcrec_dfa_site_declines(&cx->job->dfa, PCREC_DSITE_WINDOW_RESEED);'
SAB_AFTER='                  true;   /* SABOTAGE S4254 */'
