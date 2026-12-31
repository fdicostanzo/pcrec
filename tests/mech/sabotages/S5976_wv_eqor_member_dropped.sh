#!/usr/bin/env bash
# S5976 -- R-64 U3 (r424 CHECKS-2 (b)): the walk's EQ-OR membership tests one member fewer than the stop set holds (wv_mctx_init's kit_eqor count k - 1 where k > 1), so a stop on the last member is walked past. Net: G2-WV at x86-64 and x86-64-v3 (EQ-OR is an x86 membership; the walk's q16 is the bitmap): MISMATCH on a text whose stop is the set's highest member. Witness judged by cloud mechrows on this Mac: the arm64 host's g2wv runs armv8-a, where the walk has no such body; red by hand under Rosetta (G2WV_ROSETTA=1), the plant built warning-clean under clang -target x86_64-apple-darwin (r64u3fix report).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5976-wv-eqor-member-dropped'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2wv'
SAB_DESC='the walk'"'"'s EQ-OR membership omits the set'"'"'s last member'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5976. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=x86-64 --pattern "[!#%]{6}" | grep -qF "_mm_cmpeq_epi8(x, v2)"; then echo EQOR-THIRD; else echo "miss: no eqor third"; fi'
SAB_REACH_EXPECT='EQOR-THIRD'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    m->e = (kit_eqor){ m->c, d->mtype, x->m, x->k };'
SAB_AFTER='    m->e = (kit_eqor){ m->c, d->mtype, x->m, x->k > 1 ? x->k - 1 : x->k };   /* SABOTAGE S5976 */'
