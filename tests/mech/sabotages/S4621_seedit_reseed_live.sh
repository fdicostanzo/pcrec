#!/usr/bin/env bash
# S4621 -- [FLIP-LOSSES] unit 2c, arch RM-1 (flipcand_design.md rev 2.1 "Small
# refactors" 2c, `seedit-reseed-live`): a FILTER enters `reseed_cell_accepts`
# ahead of the caller that asks it (arch RM-1: "NO filter (live, reachable,
# class mask, dead) enters ahead of the caller"). Planted as the narrowest such
# filter, the one-byte family's row 0 only: the accepting cell a primed
# reseed can write sits at a later column row, so the moved landing's
# loop-top accept replay is dropped (S4484's defect, reached through the
# iterator's population instead of the call).
# Witness: S4484's, tests/lookaround/product_reseed.rxt's `(?<=abc)(?<!xabc)y*`
# block (`xabccabc`: libpcre2 8,8), `handoff`, K -3; its accepting reseed cell
# is row 5, atom 0 (lane flipref2 probe, 2026-12-18).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4621
SAB_ID='S4621-seedit-reseed-live'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='reseed_cell_accepts asks the seed image through a filter (row 0 only), so a primed reseed'"'"'s accepting later-row cell is missed and the moved landing drops the loop-top accept replay'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4621.'
SAB_REACH='"$TREE/build/pcrec-harness" --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=abc)(?<!xabc)y*'\'' && grep -q '\''RX_REQ_HANDOFF "-3"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-SEEDIT-RESEED'
SAB_REACH_EXPECT='REACH-SEEDIT-RESEED'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<=abc\)\(\?<!xabc\)y\*|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (it.state >= 0 && it.state < d->n && acc_cell(d, it.state)) return true;'
SAB_AFTER='        if (it.row == 0 && it.state >= 0 && it.state < d->n && acc_cell(d, it.state)) return true;   /* SABOTAGE S4621 */'
