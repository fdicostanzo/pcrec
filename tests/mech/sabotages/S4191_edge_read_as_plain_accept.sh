#!/usr/bin/env bash
# S4191 -- [CHECKERS] U2e-2 (d) EDGE-EMIT (lane u2e2b5, 2026-12-05; checkers.md 6.3 "the termination break reads the plain accept, not the EDGE ACCEPT", r167 C1): the termination arm at floor 0 records the PLAIN accept cell, so a negative lookbehind still pending at subject position 0 never accepts there
# Detector: tests/lookaround/product_edge.rxt under run_product_emit.sh's levers: `(?<!ab)c+` on "c" from 0 answers nomatch where PCRE2 answers (0,1), "cc" answers (1,2) for (0,2).
# ROUTE THAT FIRES (r174 CHECKS-1): LOUD, not the answer cell. The plant leaves the edge table unreferenced, so the generated-code compile under -Werror fails (`unused variable 'rx_reverse_is_accepting_at_edge'`) before any answer cell runs; the answer cells above are the BACKUP that would decide if the table stayed referenced (critic emulation: `c` from 0 and `cc` from 0 red).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4191
SAB_ID='S4191-edge-read-as-plain-accept'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the reverse walk termination at position 0 records the plain accept table, not the EDGE table'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4191.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -q "RX_DFA_START \"reverse-pass\"" r.c && grep -qF "accept_cell = rx_reverse_is_accepting_at_edge[reverse_state];" r.c && echo REACH-EDGE'
SAB_REACH_EXPECT='REACH-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='               dfa_fragf(f->cx, "%s_%s_is_accepting_at_edge[%s]", f->p, f->dir->c.name,'
SAB_AFTER='               dfa_fragf(f->cx, "%s_%s_is_accepting[%s]   /* SABOTAGE S4191 */", f->p, f->dir->c.name,'
