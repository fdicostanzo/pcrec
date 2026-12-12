#!/usr/bin/env bash
# S4500 (R-48 unit N3, lane neonn3, 2026-12-12; R-48's design note §8.3) -- vs_tbl_b's bitmap byte index shifted by 4: the block reads the wrong bitmap byte for every lane, an ANSWER bug. Detectors: G2-V at the family's target (run_g2_win.sh --v on a host of SAB_FAMILY; suite g2v) and G2-N (the D27-blinded G2 of the design note's §8.2, which lands later). Never the AND constant: & 7 -> & 15 is an equivalent mutant (bb's halves are equal).
SAB_ID='S4500-vtbl-shift-by-four'
SAB_FILE='memfn/src/window_vform.c'
SAB_SUITES='g2v'
SAB_FAMILY=arm64
SAB_DESC='the vector bitmap test indexes its 32-entry table by x >> 4 instead of x >> 3'
SAB_DOC_FIGURE='Read the current figure from a run on a host of SAB_FAMILY: bash tests/mech/run_sabotage_matrix.sh S4500. docs/dev/lanes/neonn3_report.md carries the lane run.'
SAB_REACH='"$PCREC" --features all -fmemfn-simd=armv8-a -p rx -o - --pattern "[0-9a-f]{17}"'
SAB_REACH_EXPECT='    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "    const %s y = %s(%s, %s(x, 3));\n", v, c[LC_TBL2], tn, c[LC_SHR]);'
SAB_AFTER='    kit_out(o, "    const %s y = %s(%s, %s(x, 4));\n", v, c[LC_TBL2], tn, c[LC_SHR]);   /* SABOTAGE S4500 */'
