#!/usr/bin/env bash
# S4303 -- [CHECKERS] U2e-2 (j) r175 CHECKS-2 (lane u2e2b6fix, 2026-12-05): ACCEPT-UNIFORM's EDGE arm dropped (the coordinator's VUNIE edit): `pcrec_dstate_accept_uniform` compares accept and adist only, so a state whose class views differ only in their EDGE accept reads as uniform
# Detector: tests/core/product_check.c's per-state compare (the hand-stated three-member `uni`, independent of the accessor) on the edge-arm case `(?<!ab)c\b` (reverse state 2), and its edge-arm `> 0` pin. A STRUCTURAL net: r175 found no answer moving on four such patterns (0 diff over 78,279 cells each; `(?<!ab)c|abc\b`'s emitted C moves).
# ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), core: `(?<!ab)c\b: facts: reverse: state 2 accept uniformity` in product_check (832/833) and
# in the collide pass (811/812). (The mech tree is a git archive with no .git; start_readers_check.py used to
# print a FAIL line there on every core row for want of `git ls-files`: it now lists src/ from
# the filesystem, so no such collateral FAIL remains; gitfree lane.)
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4303
SAB_ID='S4303-accept-uniform-edge-dropped'
SAB_FILE='src/core/internal.h'
SAB_SUITES="core"
SAB_DESC='(j) pcrec_dstate_accept_uniform compares accept and adist only: a state differing only in its edge accept reads as uniform'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4303.'
SAB_REACH_POP='tests/core/product_check.c|"[(][?]<!ab[)]c[\\][\\]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_dview_accept_cmp(&st->up[u], &st->up[0]) != 0) return false;'
SAB_AFTER='        if (st->up[u].accept != st->up[0].accept || st->up[u].adist != st->up[0].adist) return false;   /* SABOTAGE S4303 */'
