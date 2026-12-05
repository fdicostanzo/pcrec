#!/usr/bin/env bash
# S4131 -- [CHECKERS] U2e-2 (b) RESOLVE (lane u2e2b4, 2026-12-05): on a VIEWED reverse walk the phase switch takes the twin of the BASE state, not of the position view's state (checkers.md (b): "takes SW once from the POSITION VIEW's state")
# Detector: tests/lookaround/product_resolve.rxt under run_product_emit.sh's levers, the `(?<=ab)c*\z` block (the END view at the subject's end): the floor>0 cells `ms 3 "xab" 3 3`, `ms 3 "aab" 3 3`, `ms 4 "abab" 4 4` (r173 CHECKS-1: the cell the row used to rest on, `ab` from 2 -> `2 2` at floor 0, is answered right by (b) and is no longer its witness).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4131
SAB_ID='S4131-switch-from-base-state-not-view'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the viewed phase switch reads the base state, not the position view'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4131.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<=ab)c*\\z" && grep -qF "reverse_view_state = reverse_state = rx_reverse_twin[reverse_view_state];" r.c && echo REACH-VIEWSWITCH'
SAB_REACH_EXPECT='REACH-VIEWSWITCH'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                        f->dir->statev, f->p, m, f->dir->viewv);'
SAB_AFTER='                        f->dir->statev, f->p, m, f->dir->statev);   /* SABOTAGE S4131 */'
