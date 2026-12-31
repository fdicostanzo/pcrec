#!/usr/bin/env bash
# S5980 -- R-64 U3 (r424 CHECKS-2 (f)): `- d` dropped from the level body's FINAL-block hit and from its miss (n - d) return; S5659 holds the block-loop hit. Net: G2-WV at d > 0 (FLOOR_DPOS cases: MISMATCH on=ref+d, or a miss answered at n).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5980-wv-final-block-minus-d-dropped'
SAB_FILE='memfn/src/vany.c'
SAB_SUITES='g2wv'
SAB_DESC='a level body'"'"'s final-block hit and its miss return p and n, not p - d and n - d'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5980. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "([a-z]{2})[0-9]" | grep -qF "return rx_mf1_n - 2;"; then echo MISS-MINUS-D; else echo "miss: no miss minus d"; fi'
SAB_REACH_EXPECT='MISS-MINUS-D'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    wf_at(&lhit, last.p ? last.p : "", -k->d);      /* the final block'"'"'s hit */
    wf_at(&miss, k->n, -k->d);                      /* no member: n - d */'
SAB_AFTER='    wf_at(&lhit, last.p ? last.p : "", 0);   /* SABOTAGE S5980 */
    wf_at(&miss, k->n, 0);'
