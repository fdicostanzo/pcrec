#!/usr/bin/env bash
# S5655 -- R-64 U3: First lane by the highest lane: the lane writer counts LEADING zeros (63 - clzll) in place of trailing ones. Net: G2-WV, every level (blocks with two or more members). THE RED LINES: `MISMATCH ...`. vany's kernel shares the lane writer, so G2-any sees it too.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5655-wv-first-lane-highest'
SAB_FILE='memfn/src/vany.c'
SAB_SUITES='g2wv'
SAB_DESC='the set-find kernel takes the HIGHEST member lane of a block for its first, so a block with two or more members answers its last one'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5655. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "if (m) return i + ((size_t)__builtin_ctzll(m) >> 2);"; then echo FIRST-LANE; else echo "miss: no first lane"; fi'
SAB_REACH_EXPECT='FIRST-LANE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (row->shift) kb_printf(b, "((size_t)%s(m) >> %u)", row->ctz, row->shift);'
SAB_AFTER='    if (row->shift) kb_printf(b, "((size_t)(63 - __builtin_clzll(m)) >> %u)", row->shift);   /* SABOTAGE S5655 */'
SAB_FILE2='memfn/src/vany.c'
SAB_BEFORE2='    else            kb_printf(b, "(size_t)%s(m)", row->ctz);'
SAB_AFTER2='    else            kb_printf(b, "(size_t)(63 - __builtin_clzll(m))");   /* SABOTAGE S5655 */'
