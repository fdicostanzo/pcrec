#!/usr/bin/env bash
# S4480 -- [CHECKERS] U3 3d-B R-2 (lane u3bb, 2026-12-10; design S-NEW-10): the
# `s0-fresh` walk runs on the UNMINIMIZED machine (its call moved above
# `pcrec_minimize_dfa`). The hazard the fact states IS a minimization merge
# into `s0`, so on the subset machine it reads HOLDS where the emitted machine
# fails (r199 B-2: F-4's c1 `(?<!bc)XYZ(?:bcXYZ)*d`).
# Detector: tests/core/product_check.c (core): its independent letter walks the
# MINIMIZED machine and disagrees with the build's fact on the four fact-FAILS
# control cases. After 3d-B proper (B-7) RESEED reads the fact, so the plant
# also admits the restart there (an answer red through the decline witnesses).
# REACH: the witness's forward machine traces `s0_fresh=1` under the plant
# (unplanted: `s0_fresh=0`; SAB_REACH runs on the PLANTED build).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4480
SAB_ID='S4480-s0-fresh-on-unminimized'
SAB_FILE='src/opt/dfamemo.c'
SAB_SUITES='core'
SAB_DESC='the s0-fresh walk runs on the unminimized machine (above pcrec_minimize_dfa), where the merge it states has not happened (3d-B S-NEW-10)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4480.'
SAB_REACH_POP='tests/core/product_check.c|\(\?<!bc\)XYZ\(\?:bcXYZ\)\*d|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!d->island && !nfa->lower.marks) pcrec_minimize_dfa(cx, d);'
SAB_AFTER='    if (!reverse && nfa->prime && pcrec_dfa_primed(d))
        d->facts.s0_fresh = pcrec_dfa_s0_fresh(cx, d, nfa->prime);   /* SABOTAGE S4480 */
    const bool s4480_fresh = d->facts.s0_fresh;
    if (!d->island && !nfa->lower.marks) pcrec_minimize_dfa(cx, d);
    d->facts.s0_fresh = s4480_fresh;'
SAB_FILE2='src/opt/dfamemo.c'
SAB_BEFORE2='        d->facts.s0_fresh = pcrec_dfa_s0_fresh(cx, d, nfa->prime);
'
SAB_AFTER2='        (void)0;   /* SABOTAGE S4480: the walk ran above the minimization */
'
