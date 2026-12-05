#!/usr/bin/env bash
# S4190 -- [CHECKERS] U2e-2 (d) EDGE-EMIT + the floor decision (lane u2e2b5, 2026-12-05, r173b ruling 3): the phase switch moves the floor to 1, not 0, so a RESOLVE walk never reaches the edge arm and a negative lookbehind pending at subject position 0 loses its start
# Detector: tests/lookaround/product_edge.rxt under run_product_emit.sh's levers: `(?<!ab)c+` on "bcc" from 1 answers a later start or nomatch where PCRE2 answers (1,3) (the twin walks to 0 and reads the edge). This is the floor's VALUE net (the deleted resolve floor's S4171 was a spelling pin).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4190
SAB_ID='S4190-switch-floor-left-above-zero'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the phase switch moves the reverse floor to 1 instead of 0: the RESOLVE twin never reaches the edge arm'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4190.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -qF "reverse_floor = 0;" r.c && echo REACH-FLOOR0'
SAB_REACH_EXPECT='REACH-FLOOR0'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%s%s = 0;\n", ind, f->bound);'
SAB_AFTER='    pcrec_sb_printf(c, "%s%s = 1;   /* SABOTAGE S4190 */\n", ind, f->bound);'
