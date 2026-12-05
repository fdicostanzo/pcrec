#!/usr/bin/env bash
# S4230 -- [CHECKERS] U2e-2 (d) EDGE-EMIT nets (lane u2e2b5fix, 2026-12-05, r174 CHECKS-2, coordinator plant VNB): the floor-0 arm records the edge but no longer stops, so the walk steps on and reads `subject[-1]`, one byte below the subject
# Detector: tests/lookaround/run_product_emit.sh's RESOLVE section, whose driver now copies the subject into an EXACT-SIZE heap block: the one-byte under-read is an ASan report (heap-buffer-overflow). Every ANSWER is unchanged by the plant on a static buffer (the byte below is whatever the layout holds), so only the sanitizer sees it (before r174 the driver passed argv storage, which ASan does not guard: prodemit was green).
# ACTUAL red cells on the plant (closure r174b CLOSURE-2, the coordinator's prodemit log; each a heap-buffer-overflow in RESOLVE): `(?<!ab)c+` on `cc` from 0; `(?<!ab)c+` `-fno-premul-table` on `c` from 0; `(?<!ab)c*\z` on the empty subject from 0. Only walks whose floor is 0 FROM THE START step on: from a start above 0 (`bcc` from 1) the switch lands the walk at 0 in a RESOLVE state whose twin is STOP, so the arm's twin step and dead test stop it before `subject[-1]` (green on this plant).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4230
SAB_ID='S4230-edge-arm-loses-break'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the floor-0 arm records the edge and no longer breaks: the reverse walk reads one byte below the subject'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4230.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -qF "reverse_floor == 0" r.c && grep -qF "rx_reverse_is_accepting_at_edge[reverse_state]" r.c && echo REACH-FLOOR0-ARM'
SAB_REACH_EXPECT='REACH-FLOOR0-ARM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    emit_edge_record(c, f, dfa_fragf(f->cx, "%s    ", ind));
    pcrec_sb_printf(c, "%s    break;\n%s}\n", ind, ind);'
SAB_AFTER='    emit_edge_record(c, f, dfa_fragf(f->cx, "%s    ", ind));
    pcrec_sb_printf(c, "%s}\n", ind);   /* SABOTAGE S4230 */'
