# S4400 -- K178 (lane k178fix, 2026-12-06): the run walk's live-cell rule removed: every start-index column cell is a start again, so an infeasible cell's seed (`(?<=ab)(?<!b)c`'s "last byte b" row x "last byte not b" atom) keeps a never-matching product's accept reachable
# Detector: tests/lookaround/run_product_emit.sh's FILES row for tests/lookaround/product_never.rxt (every block's artifact must stamp RX_DFA_SCAN "empty"; under the plant they stamp "unanchored").
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4400
SAB_ID='S4400-never-walk-all-seed-cells'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the never-match walk starts in every start-index column cell, infeasible ones included'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4400.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<=ab)(?<!b)c" && grep -q "_DFA_SCAN *\"empty\"" r.c && echo REACH-NEVER-CELL'
SAB_REACH_EXPECT='REACH-NEVER-CELL'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (live && !live[(size_t)r * (size_t)d->natoms + (size_t)u]) continue;'
SAB_AFTER='            (void)live;   /* SABOTAGE S4400 */'
