#!/usr/bin/env bash
# S5982 -- R-64 U3 (r424 CHECKS-2 (h)): the walk table's OVER test inverted (a level row holds where the slot row is NOT one it is over), so no walk level renders at any target. Net: G2-WV's floors (its rendered-writer floors and FLOOR_DPOS count the ON bodies, r424 ANSWERS-1). The fit test's ADMIT direction has no reachable red today (no site's rendering exceeds its guarded_max; r64u3fix report, CHECKS-2 (h)); this row holds the predicate's wiring.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5982-wv-over-test-inverted'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2wv'
SAB_DESC='the walk table'"'"'s OVER test is inverted, so no walk level row holds'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5982. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF "walk-vector@q16"; then echo WALK-ROW; else echo "miss: no walk row"; fi'
SAB_REACH_EXPECT='WALK-ROW'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return over && d->applies(x, d);'
SAB_AFTER='    return !over && d->applies(x, d);   /* SABOTAGE S5982 */'
