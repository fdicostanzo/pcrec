#!/usr/bin/env bash
# S5654 -- R-64 U3: q16 bit index `x & 7` -> `x >> 5` on `bb` (vs_tbl_member, shared by V and the walk form's q16 body). Net: G2-WV at armv8-a (sets with a partial bitmap byte and a hit inside a block) and G2-V's unit at armv8-a. THE RED LINES: `MISMATCH ...`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5654-wv-q16-bit-index'
SAB_FAMILY=arm64   # q16 is the arm64 level: on a host of another family the row reads SKIPPED-other-family (its reach still runs)
SAB_FILE='memfn/src/window_vform.c'
SAB_SUITES='g2wv g2v'
SAB_DESC='the bitmap membership'"'"'s bit index is x >> 5 rather than x & 7, so a set with a partial bitmap byte tests the wrong bit'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5654. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7)))"; then echo BIT-INDEX; else echo "miss: no bit index"; fi'
SAB_REACH_EXPECT='BIT-INDEX'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "%sconst %s z = %s(%s, %s(x, %s(7)));\n", ind, v, c[LC_TBL1], bn, c[LC_AND],'
SAB_AFTER='    kit_out(o, "%sconst %s z = %s(%s, %s(x, 5));\n", ind, v, c[LC_TBL1], bn, c[LC_SHR], /* SABOTAGE S5654 */'
