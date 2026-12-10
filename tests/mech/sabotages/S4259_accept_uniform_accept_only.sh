#!/usr/bin/env bash
# S4259 -- [CHECKERS] U2e-2 (j) (lane u2e2b6, 2026-12-05): ACCEPT-UNIFORM's revert plant: `pcrec_dstate_accept_uniform`
# compares `accept` alone (r164 R-15's unwitnessed general form, checkers.md (j)).
# Detector: tests/core/product_check.c's per-state compare (a HAND-STATED three-member `uni`, independent of the
# accessor this plant edits), on the (j) witness `abcd\b|ab(?=cd)` (E-3: 3 states agree in accept, differ in distance).
# ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d): core: `abcd\b|ab(?=cd): facts: search: state 7 accept uniformity` and (an accept-only
# compare also drops the edge member) `(?<!ab)c\b: facts: reverse: state 2 accept uniformity`, product_check 831/833,
# collide 810/812; prodemit (r175 CHECKS-1, an ANSWER net): product_value.rxt `passed 57 failed 2` under the levers
# (the anchored `^(?:abcd\b|ab(?=cd))` reaches the per-class decode: `abcda` from 0 answers 0,4, libpcre2 0,2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4259
SAB_ID='S4259-accept-uniform-accept-only'
SAB_FILE='src/core/internal.h'
SAB_SUITES="core prodemit"
SAB_DESC='(j) pcrec_dstate_accept_uniform compares accept alone: the abcd\b|ab(?=cd) states that agree in accept and differ in distance read as uniform'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4259.'
SAB_REACH_POP='tests/core/product_check.c|"abcd[\\][\\]b[|]ab[(][?]=cd[)]"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_dview_accept_cmp(&st->up[u], &st->up[0]) != 0) return false;'
SAB_AFTER='        if (st->up[u].accept != st->up[0].accept) return false;   /* SABOTAGE S4259 */'
