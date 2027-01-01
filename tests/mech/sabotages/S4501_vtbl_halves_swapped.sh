#!/usr/bin/env bash
# S4501 (R-48 unit N3, lane neonn3, 2026-12-12; R-48's design note §8.3) -- vs_tbl_b's table index order: the two halves of the 32-byte bitmap swapped, so bytes 0x00-0x7f read the 0x80-0xff half. ANSWER bug. Detectors: G2-V at the family's target (suite g2v) and G2-N (suite g2n).
SAB_ID='S4501-vtbl-halves-swapped'
SAB_FILE='memfn/src/window_vform.c'
SAB_SUITES='g2v g2n'
SAB_FAMILY=arm64
SAB_DESC='the vector bitmap test loads its two 16-byte table halves in swapped order'
SAB_DOC_FIGURE='Read the current figure from a run on a host of SAB_FAMILY: bash tests/mech/run_sabotage_matrix.sh S4501. docs/dev/lanes/neonn3_report.md carries the lane run.'
SAB_REACH='"$PCREC" --features all -fmemfn-simd=armv8-a -p rx -o - --pattern "[0-9a-f]{17}"'
SAB_REACH_EXPECT='    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-12-30 (lane r64u3, [MEMFN] R-64 U3): the site moved into vs_tbl_setup (window_vform.c), the table setup V and the walk's q16 level share since U3 (the table's name an argument); same
# detector, same arm.
SAB_BEFORE='    kb_printf(t_, " };\n    const %s t = { { %s(%s), %s(%s + 16) } };\n", v2, ld, mn, ld, mn);'
SAB_AFTER='    kb_printf(t_, " };\n    const %s t = { { %s(%s + 16), %s(%s) } };\n", v2, ld, mn, ld, mn);   /* SABOTAGE S4501 */'
