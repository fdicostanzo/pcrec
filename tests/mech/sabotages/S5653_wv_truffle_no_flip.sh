#!/usr/bin/env bash
# S5653 -- R-64 U3: Truffle without the 0x80 flip (vs_nib_member, shared by V and the walk form's w32 body). Net: G2-WV at x86-64-v3 (sets with members in 128..255; amd64 toolchain: the cloud, or Rosetta on an arm64 Mac with G2WV_ROSETTA=1) and G2-V's unit at x86-64-v3. Witness judged by cloud mechrows on this Mac: the arm64 host's g2wv and g2v run armv8-a, which has no truffle.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5653-wv-truffle-no-flip'
SAB_FAMILY=amd64   # truffle is the w32 row only: on a host of another family the row reads SKIPPED-other-family (its reach still runs)
SAB_FILE='memfn/src/window_vform.c'
SAB_SUITES='g2wv g2v'
SAB_DESC='the truffle membership looks the high nibble table up with the block itself rather than the block XOR 0x80, so every member in 128..255 is missed and some non-members hit'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5653. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=x86-64-v3 --pattern "\\d{8}" | grep -qF -- "_mm256_xor_si256(x, _mm256_set1_epi8(-128))"; then echo TRUFFLE-FLIP; else echo "miss: no truffle flip"; fi'
SAB_REACH_EXPECT='TRUFFLE-FLIP'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "), %s(x, %s(-128)));\n", c[LC_XOR], c[LC_SET1]);'
SAB_AFTER='    kit_out(o, "), x);\n"); (void)c[LC_XOR];   /* SABOTAGE S5653 */'
