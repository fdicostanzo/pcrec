#!/usr/bin/env bash
# S5977 -- R-64 U3 (r424 CHECKS-2 (c)): the w16 RANGES lane test compares MINU(t, q) with q, not t (x - lo >= hi - lo, not <=), so a range's members are missed and its outside bytes taken. The verifier's hand plant moved answers (END 4 vs 14). Net: G2-WV at x86-64 (range sets). Witness judged by cloud mechrows on this Mac: the arm64 host's g2wv runs armv8-a, where the walk has no such body; red by hand under Rosetta (G2WV_ROSETTA=1), the plant built warning-clean under clang -target x86_64-apple-darwin (r64u3fix report).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5977-wv-ranges-lane-test-flipped'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2wv'
SAB_DESC='the walk'"'"'s w16 range lane test reads MINU(t, q) == q, the complement of the range plus its top'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5977. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=x86-64 --pattern "\\d{8}" | grep -qF "_mm_cmpeq_epi8(_mm_min_epu8(t0, q0), t0)"; then echo RANGE-LANE; else echo "miss: no range lane"; fi'
SAB_REACH_EXPECT='RANGE-LANE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            kit_out(o, "%s%s(%s(t%u, q%u), t%u)%s", j ? ", " : "", c[LC_CMPEQ], c[LC_MINU], j, j,'
SAB_AFTER='            kit_out(o, "%s%s(%s(t%u, q%u), q%u)%s", j ? ", " : "", c[LC_CMPEQ], c[LC_MINU], j, j,   /* SABOTAGE S5977 */'
