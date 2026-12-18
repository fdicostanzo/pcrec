#!/usr/bin/env bash
# S4622 -- [FLIP-LOSSES] unit 2c, arch RM-1 (flipcand_design.md rev 2.1 "Small
# refactors" 2c, `seedit-pre8-s1g`): REACH-ONLY. `dfa_form_derive`'s
# precondition (8) asks the seed-image iterator WITHOUT its `s1g` opt-in, so
# the re-derivation never checks the `\G` family's cells against the scan-edge
# heads.
# WHY NO DETECTOR: precondition (8) is an internal-error re-derivation that
# never fires on a valid compile, so a narrower check reads the same artifact.
# THE COUNTING WITNESS: `(?<=abc)(?<!xabc)y*` enters the (8) loop (scan edges
# `range`, the reseeding `handoff` prefilter, a primed column of 8 rows), so
# the planted iterator skips its `s1g` cells there. MEASURED (lane flipref2,
# 2026-12-18, a temporary probe over the 7,171 corpus patterns): NO compile
# reaching the loop has `s1g[] != s1u[]` (a primed `\G` host routes to the VM,
# start_readers.tsv's `dfa_gstart_dead` row), so the design's "primed `\G`
# compile" witness does not exist on the DFA route today; the witness above
# reaches the `s1g` cells, which equal the row-0 cells.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4622
SAB_ID='S4622-seedit-pre8-s1g'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='precondition (8) iterates the seed image without the s1g opt-in, so the \G family'"'"'s cells are never checked against the scan-edge heads; REACH-ONLY (the check never fires on a valid compile)'
SAB_DOC_FIGURE='REACH-ONLY by design (flipcand_design.md 2c). Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4622.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=abc)(?<!xabc)y*'\'' && grep -q '\''^#define RX_DFA_SCAN_EDGE "range"'\'' "$REACH_TMP/o.c" && grep -q '\''^#define RX_DFA_PREFILTER "handoff"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\['\'' "$REACH_TMP/o.c" && echo REACH-SEEDIT-PRE8'
SAB_REACH_EXPECT='REACH-SEEDIT-PRE8'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<=abc\)\(\?<!xabc\)y\*|1'
SAB_EXPECT=UNDETECTED
SAB_COUNT=1
SAB_BEFORE='        for (PcrecSeedIter it = pcrec_dfa_seed_iter(d, true);'
SAB_AFTER='        for (PcrecSeedIter it = pcrec_dfa_seed_iter(d, false);   /* SABOTAGE S4622 */'
