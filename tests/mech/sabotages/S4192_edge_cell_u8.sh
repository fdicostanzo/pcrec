#!/usr/bin/env bash
# S4192 -- [CHECKERS] U2e-2 (d) EDGE-EMIT (lane u2e2b5, 2026-12-05; checkers.md gate item 7's u8 EDGE plant, re-derived per r173 ANSWERS-1): the EDGE table's element type is always unsigned char, so an edge distance above 254 wraps and the start is wrong
# Detector: tests/lookaround/product_edge.rxt under run_product_emit.sh's levers: `(?<!x{300})c+` on x^299 c from 0 (edge 299, cell 300) answers a wrong start where PCRE2 answers (299,300). (r173's candidate `(?<=a{300})c*\z` needs no edge cell: (b) answers it.)
# ROUTE THAT FIRES (r174 CHECKS-1): LOUD, not the answer cell. The u8 table's 300 cell is a constant out of range, so the generated-code compile under -Werror fails (`-Werror=overflow`, 256 -> 0) before any answer cell runs; the answer cell above (`43,300`) is the BACKUP that decides if a narrower overflow compiled clean.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4192
SAB_ID='S4192-edge-cell-u8'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the reverse EDGE table is always unsigned char: an edge distance above 254 wraps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4192.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<!x{300})c+" && grep -qF "static const short rx_reverse_is_accepting_at_edge" r.c && echo REACH-WIDE-EDGE'
SAB_REACH_EXPECT='REACH-WIDE-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    emit_state_table(c, f, pcrec_tbl_type(span, 2),'
SAB_AFTER='    emit_state_table(c, f, "unsigned char" /* SABOTAGE S4192 */,'
# re-anchored by u2e2b6fix (r175, 2026-12-05): the per-state table loop takes the FORM (StateCellFn(const DfaForm *, int)); the plant is unchanged in effect
