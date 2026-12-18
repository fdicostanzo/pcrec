#!/usr/bin/env bash
# S4620 -- [FLIP-LOSSES] unit 2c, arch RM-1 (flipcand_design.md rev 2.1 "Small
# refactors" 2c, `seedit-unanch-rows`; r244 F7): REACH-ONLY. `unanch_start`'s
# seed-image iterator stops after row 0, so the start-accept widening
# (`start_acc`) never asks a primed machine's column rows past 0.
# WHY NO DETECTOR: that loop feeds only `start_acc`, a widening the code
# records as NOT load-bearing (emit_dfa.c, `unanch_start`'s "THE WIDENING IS
# BELT-AND-BRACES" paragraph: 21 corpus artifacts and 0 answers when narrowed,
# "ships NO sabotage row"), and on the natural primed witnesses the offset-0
# prefilter does not apply, so no answer or byte detector exists.
# THE COUNTING WITNESS: `(?<=abc)(?<!xabc)y*` (tests/lookaround/product_reseed.rxt)
# is a primed machine (8 column rows) whose fs does NOT accept and whose cell
# at row 5, atom 0 DOES: the planted loop's `start_acc` flips true -> false
# there (measured by a temporary probe, lane flipref2, 2026-12-18; 16 corpus
# patterns carry such a cell). The reach below holds the witness primed and
# under the handoff prefilter; SAB_REACH_POP counts it in the corpus.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4620
SAB_ID='S4620-seedit-unanch-rows'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='harness prodemit'
SAB_HARNESS_TARGET='tests/lookaround/product_reseed.rxt'
SAB_DESC='unanch_start reads only row 0 of the start-index column (the seed-image iterator stops after row 0), so the start-accept widening misses a primed machine'"'"'s accepting later-row cell; REACH-ONLY (the widening is not load-bearing)'
SAB_DOC_FIGURE='REACH-ONLY by design (flipcand_design.md 2c, r244 F7). Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4620.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=abc)(?<!xabc)y*'\'' && grep -q '\''^#define RX_DFA_PREFILTER "handoff"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\['\'' "$REACH_TMP/o.c" && echo REACH-SEEDIT-UNANCH'
SAB_REACH_EXPECT='REACH-SEEDIT-UNANCH'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<=abc\)\(\?<!xabc\)y\*|1'
SAB_EXPECT=UNDETECTED
SAB_COUNT=1
SAB_BEFORE='        for (PcrecSeedIter it = pcrec_dfa_seed_iter(fd, false);'
SAB_AFTER='        for (PcrecSeedIter it = { .k = -1, .rows = 1 };   /* SABOTAGE S4620 */'
