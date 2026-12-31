#!/usr/bin/env bash
# S5650 -- R-64 U3: Entry clause `N - (C + d) < VW` -> `< VW - 1`. Net: G2-WV layout L (the subject flush against a PROT_NONE page before s; the final block at s + (n - VW) reads s - 1 where c + d = 0) and layout S (members below the entry: a false hit). THE RED LINES: run_g2_wv.py's `FAULT ...` / `MISMATCH ...` and `driver: answers differ or faulted`. The kernel is vany's too (mf_kernel_find_any), so G2-any sees it as well.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5650-wv-entry-bound-off-by-one'
SAB_FILE='memfn/src/vany.c'
SAB_SUITES='g2wv'
SAB_DESC='the set-find kernel'"'"'s entry clause admits a call with VW - 1 bytes left, so its final block reads one byte before the entry position'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5650. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "rx_mf1_n - rx_mf1_c < 16) return rx_mf1_wv__body"; then echo ENTRY-AT-VW; else echo "miss: no entry at vw"; fi'
SAB_REACH_EXPECT='ENTRY-AT-VW'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            atp.p, l->vw, k->fall, k->s, k->n, k->pos);'
SAB_AFTER='            atp.p, l->vw - 1, k->fall, k->s, k->n, k->pos);   /* SABOTAGE S5650 */'
