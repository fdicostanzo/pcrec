#!/usr/bin/env bash
# S5651 -- R-64 U3: Whole-block bound `N - i >= VW` -> `>= VW - 1`. Net: G2-WV layout U (the guard after s + n): cells with N - i = VW - 1 after at least one block. THE RED LINES: `FAULT ...` / `MISMATCH ...`, `driver: answers differ or faulted`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5651-wv-block-bound-off-by-one'
SAB_FILE='memfn/src/vany.c'
SAB_SUITES='g2wv'
SAB_DESC='the set-find kernel'"'"'s whole-block loop runs a block with VW - 1 bytes left, so it reads one byte past the subject and, unless that byte is a member, i passes n and the loop runs on'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5651. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "for (; rx_mf1_n - i >= 16; i += 16) {"; then echo BLOCK-LOOP; else echo "miss: no block loop"; fi'
SAB_REACH_EXPECT='BLOCK-LOOP'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='               "    for (; %s - i >= %u; i += %u) {\n", at.p, k->n, l->vw, l->vw);'
SAB_AFTER='               "    for (; %s - i >= %u; i += %u) {\n", at.p, k->n, l->vw - 1, l->vw);   /* SABOTAGE S5651 */'
