#!/usr/bin/env bash
# S4622 -- [FLIP-LOSSES] unit 2c, arch RM-1 (flipcand_design.md rev 2.1 "Small
# refactors" 2c, `seedit-pre8-s1g`; r247 CHECKS-2+4): `dfa_form_derive`'s
# precondition (8) builds its iterator with the plain constructor instead of
# `pcrec_dfa_seed_iter_g`, so the re-derivation never checks the `\G` family's
# cells against the scan-edge heads.
# DETECTED BY `core`: tests/core/start_readers.tsv's `dfa_form_derive` row
# counts the call `+pcrec_dfa_seed_iter_g` (the census binds "precondition (8)
# reads s1g"), so the plant is census-red in start_readers_check.py.
# NO ANSWER OR BYTE MOVES: precondition (8) is an internal-error re-derivation
# that never fires on a valid compile. THE COUNTING WITNESS:
# `(?<=abc)(?<!xabc)y*` enters the (8) loop (forward scan edges, the reseeding
# `handoff` prefilter, a primed column of 8 rows), but every `s1g` cell the
# plant drops there is `s0` (population count, not a discriminating cell: `s0`
# is exempt first in `seed_cell_not_edge_head`, and its heads are unbounded
# `while` runs, exempt on a primed machine). MEASURED (r247, 12 compiles): no
# `\G` compile on the DFA route enters (8) at all (prefilter none, scan edge
# none; a primed `\G` host routes to the VM, start_readers.tsv's
# `dfa_gstart_dead` row), so the design's "primed `\G` compile" witness does
# not exist today and the s1g opt-in re-checks row-0 cells only.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4622
SAB_ID='S4622-seedit-pre8-s1g'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='core'
SAB_DESC='precondition (8) iterates the seed image without the s1g opt-in, so the \G family'"'"'s cells are never checked against the scan-edge heads; the start-readers census (core) binds the call'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4622.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=abc)(?<!xabc)y*'\'' && grep -q '\''^ *rx_forward_scan_edge:;'\'' "$REACH_TMP/o.c" && grep -q '\''^#define RX_DFA_PREFILTER "handoff"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\['\'' "$REACH_TMP/o.c" && echo REACH-SEEDIT-PRE8'
SAB_REACH_EXPECT='REACH-SEEDIT-PRE8'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<=abc\)\(\?<!xabc\)y\*|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (PcrecSeedIter it = pcrec_dfa_seed_iter_g(d);'
SAB_AFTER='        for (PcrecSeedIter it = pcrec_dfa_seed_iter(d);   /* SABOTAGE S4622 */'
