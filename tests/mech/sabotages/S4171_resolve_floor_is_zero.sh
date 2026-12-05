#!/usr/bin/env bash
# S4171 -- [CHECKERS] U2e-2 (b) RESOLVE nets (lane u2e2b4fix, 2026-12-05, r173 CHECKS-5/MEMORY-1): the resolve floor DECLARATION spelled 0: a SPELLING pin (answer-identical; a floor of 0 reads at most one byte below the resolve floor, r173b NETS-1; the value plant VF1 is green on every net)
# Detector (a SPELLING pin: detector and REACH are the same grep of the one emitted declaration): tests/lookaround/run_product_emit.sh's RESOLVE row text-pins `reverse_resolve_floor = search_from > 2 ? search_from - 2 : 0;` on `(?<=ab)c+` (no answer moves).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4171
SAB_ID='S4171-resolve_floor_is_zero'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the resolve floor DECLARATION spelled 0: a SPELLING pin (answer-identical; a floor of 0 reads at most one byte below the resolve floor, r173b NETS-1; the value plant VF1 is green on every net)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4171.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa  -p rx --features all -o r.c --pattern "(?<=ab)c+" && grep -qF "reverse_resolve_floor = search_from > 2 ? search_from - 2 : 0;" r.c && echo REACH-FLOOR'
SAB_REACH_EXPECT='REACH-FLOOR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sconst size_t %s = search_from > %d ? search_from - %d : 0;\n",
                    ind, f->resolve_floor, b, b);'
SAB_AFTER='    pcrec_sb_printf(c, "%sconst size_t %s = 0;   /* SABOTAGE S4171 */\n", ind, f->resolve_floor); (void)b;'
