#!/usr/bin/env bash
# S4172 -- [CHECKERS] U2e-2 (b) RESOLVE nets (lane u2e2b4fix, 2026-12-05, r173 CHECKS-6): the twin table repeats each row ncls times on the INDEXED layout too: twin[state] reads another state row (635 of 78,279 cells wrong on (?<=ab)c+)
# Since r174 STRUCTURE-1 the spacing rule is ONE loop (`emit_state_table`, shared by the accept, twin and edge tables), so this plant moves all three; the twin cells below stay its detector.
# Detector: tests/lookaround/run_product_emit.sh's RESOLVE cells compiled with -fno-premul-table (`aabc` from 2 answers nomatch, libpcre2 3,4).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4172
SAB_ID='S4172-twin_table_indexed_rows_repeated'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the twin table repeats each row ncls times on the INDEXED layout too: twin[state] reads another state row (635 of 78,279 cells wrong on (?<=ab)c+)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4172.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -fno-premul-table -p rx --features all -o r.c --pattern "(?<=ab)c+" && grep -qF "rx_reverse_twin[7] = {" r.c && echo REACH-INDEXED'
SAB_REACH_EXPECT='REACH-INDEXED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    int rep_n = f->repr->acc_wide ? d->ncls : 1;'
SAB_AFTER='    int rep_n = d->ncls;   /* SABOTAGE S4172 */'
# re-anchored by u2e2b6fix (r175, 2026-12-05): the per-state table loop takes the FORM (StateCellFn(const DfaForm *, int)); the plant is unchanged in effect
