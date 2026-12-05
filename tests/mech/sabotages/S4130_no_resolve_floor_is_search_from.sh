#!/usr/bin/env bash
# S4130 -- [CHECKERS] U2e-2 (b) RESOLVE (lane u2e2b4, 2026-12-05): no RESOLVE: the reverse walk's floor stays `search_from` (no twin, no switch), so a lookbehind still pending at the start answers nomatch or a later start
# Detector: tests/lookaround/product_resolve.rxt under run_product_emit.sh's levers: `(?<=ab)c+` on "abc" from 2 answers nomatch where PCRE2 answers (2,3); the file's REACH (`rx_reverse_twin[`) also goes red.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4130
SAB_ID='S4130-no-resolve-floor-is-search-from'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='no RESOLVE: the reverse floor stays search_from, the phase switch is never emitted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4130.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<=ab)c+" && grep -q "reverse_floor = reverse_resolve_floor;" r.c && echo REACH-RESOLVE'
SAB_REACH_EXPECT='REACH-RESOLVE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (dir->reverse && pcrec_dfa_resolves(d)) {'
SAB_AFTER='    if (0) {   /* SABOTAGE S4130 */'
