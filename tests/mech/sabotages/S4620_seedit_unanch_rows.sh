#!/usr/bin/env bash
# S4620 -- [FLIP-LOSSES] unit 2c, arch RM-1 (flipcand_design.md rev 2.1 "Small
# refactors" 2c, `seedit-unanch-rows`; r244 F7, re-spelled by r247 CHECKS-1+3):
# `unanch_start`'s seed-image iterator stops after row 0 (the constructor call
# is KEPT, its `rows` clamped to 1 in the init expression, so the census row
# that rests on the call stays green and the plant models the named defect
# alone), so the start-accept widening (`start_acc`) never asks a primed
# machine's column rows past 0.
# NO ANSWER MOVES: `start_acc` is a widening the code records as NOT
# load-bearing (emit_dfa.c, `unanch_start`'s "THE WIDENING IS BELT-AND-BRACES"
# paragraph). BUT BYTES DO: `start_acc` feeds `if (!start_acc && o->cand.usable)`
# (the offset-0 prefilter choice), so a primed machine whose fs does not
# accept and whose later-row cell does stays `RX_DFA_PREFILTER "none"` in the
# subject and takes `byte-class`/`memchr` under the plant (r247: 6 corpus
# patterns at default flags and 6 under --engine=dfa, answers equal). The
# witness is the STAMPS table of tests/lookaround/run_product_emit.sh
# (`none|(?<=c|zca)a*`, `none|(?<=a|bc)d*`), so prodemit reads this row
# DETECTED by the stamp, not by an answer.
# THE COUNTING WITNESS: `(?<=c|zca)a*` (tests/lookaround/product_value.rxt) is
# primed with a non-accepting fs and an accepting later-row cell.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4620
SAB_ID='S4620-seedit-unanch-rows'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='unanch_start reads only row 0 of the start-index column (the iterator keeps its constructor but stops after row 0), so the start-accept widening misses a primed machine'"'"'s accepting later-row cell and the offset-0 prefilter stamp moves off none'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4620.'
SAB_REACH='"$TREE/build/pcrec-harness" --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=c|zca)a*'\'' && grep -q '\''^#define RX_DFA_PREFILTER "none"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\['\'' "$REACH_TMP/o.c" && echo REACH-SEEDIT-UNANCH'
SAB_REACH_EXPECT='REACH-SEEDIT-UNANCH'
SAB_REACH_POP='tests/lookaround/product_value.rxt|^pattern \(\?<=c\|zca\)a\*|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (PcrecSeedIter it = pcrec_dfa_seed_iter(fd);'
SAB_AFTER='        for (PcrecSeedIter it = pcrec_dfa_seed_iter(fd), *sab_it = (it.rows = 1, &it);   /* SABOTAGE S4620 */'
