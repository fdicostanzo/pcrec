#!/usr/bin/env bash
# S5978 -- R-64 U3 (r424 CHECKS-2 (d)): the walk's truffle reduction drops its complement (MOVEMASK(CMPEQ(member, 0)) unflipped: the NON-member lanes), so the walk stops on the first non-member. Net: G2-WV at x86-64-v3 (truffle sets). Witness judged by cloud mechrows on this Mac: the arm64 host's g2wv runs armv8-a, where the walk has no such body; red by hand under Rosetta (G2WV_ROSETTA=1), the plant built warning-clean under clang -target x86_64-apple-darwin (r64u3fix report).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5978-wv-truffle-no-complement'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2wv'
SAB_DESC='the walk'"'"'s truffle mask is the non-member lanes (the ~ of its first-lane reduction dropped)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5978. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=x86-64-v3 --pattern "\\d{8}" | grep -qF "(unsigned)~_mm256_movemask_epi8(_mm256_cmpeq_epi8("; then echo TRUFFLE-NOT; else echo "miss: no truffle not"; fi'
SAB_REACH_EXPECT='TRUFFLE-NOT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kit_out(o, "%s%s m = (%s)~%s(%s(%s, %s()));\n", ind, mt, mt, c[LC_MOVEMASK], c[LC_CMPEQ],'
SAB_AFTER='        kit_out(o, "%s%s m = (%s)%s(%s(%s, %s()));\n", ind, mt, mt, c[LC_MOVEMASK], c[LC_CMPEQ],   /* SABOTAGE S5978 */'
