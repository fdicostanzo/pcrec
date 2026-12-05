#!/usr/bin/env bash
# S4193 -- [CHECKERS] U2e-2 (d) EDGE-EMIT (lane u2e2b5, 2026-12-05; checkers.md 6.3 "the reverse INIT resolves lookbehind obligations (the END view kills them)"): S3794's edit (the reverse machine reads its upcoming side from the RIGHT edge, so pending lookbehind obligations resolve at the walk's own start, pos == n) seen through the EMITTED reverse walk rather than product_check
# Detector: tests/lookaround/product_resolve.rxt under run_product_emit.sh's levers: the empty END-view matches of `(?<=ab)c*\z` (`ab` from 2, `xab`/`aab` from 3, `abab` from 4) answer nomatch where PCRE2 answers an empty match at the end: the walk starts in the END view at n with `(?<=ab)` pending, and the plant resolves it there. 6.3's own witness `ab(?<=ab)$` is a fixed-width end-minus-width host with no reverse walk, and product_edge.rxt's `[ab]+(?<=ab)$` stays green (its obligation is read by the match's own bytes). Same edit as S3794 (core, product_check).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4193
SAB_ID='S4193-rev-init-resolves-upcoming'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the reverse product reads its upcoming side from the right edge: lookbehind obligations resolve at the reverse walk start, seen by the emitted walk'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4193.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<=ab)c*\\z" && grep -q "RX_DFA_START \"reverse-pass\"" r.c && grep -q "reverse_view_state" r.c && echo REACH-REVPASS-VIEW'
SAB_REACH_EXPECT='REACH-REVPASS-VIEW'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    sd.up_abs    = m->reverse ? sd.left_abs : sd.right_abs;'
SAB_AFTER='    sd.up_abs    = sd.right_abs; /* SABOTAGE S4193 */'
