#!/usr/bin/env bash
# S4502 (R-48 unit N3, lane neonn3, 2026-12-12; R-48's design note §8.3) -- vs_tbl_b's reduction compared with 0 instead of 255: a block passes iff some lane is a non-member. ANSWER bug. Detectors: G2-V at the family's target (suite g2v) and G2-N (suite g2n).
SAB_ID='S4502-vtbl-all-true-is-zero'
SAB_FILE='memfn/src/window_vform.c'
SAB_SUITES='g2v g2n'
SAB_FAMILY=arm64
SAB_DESC='the vector bitmap test accepts a block when the lane minimum is 0 instead of 255'
SAB_DOC_FIGURE='Read the current figure from a run on a host of SAB_FAMILY: bash tests/mech/run_sabotage_matrix.sh S4502. docs/dev/lanes/neonn3_report.md carries the lane run.'
SAB_REACH='"$PCREC" --features all -fmemfn-simd=armv8-a -p rx -o - --pattern "[0-9a-f]{17}"'
SAB_REACH_EXPECT='    return vminvq_u8(vtstq_u8(y, z)) == 255;'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "    return %s(%s(y, z)) == 255;\n}\n\n", c[LC_MINV], c[LC_TST]);'
SAB_AFTER='    kit_out(o, "    return %s(%s(y, z)) == 0;\n}\n\n", c[LC_MINV], c[LC_TST]);   /* SABOTAGE S4502 */'
