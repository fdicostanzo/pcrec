#!/usr/bin/env bash
# S5668 -- R-64 U3: Entry clause `C + d >= N ||` dropped (r395 R1). Net: G2-WV layout U (the guard after s + n) at d > 0 with c + d > n (the entry-clause cells, counted by run_g2_wv.py, floor FLOOR_ENTRY). THE RED LINES: `FAULT ...` and `driver: answers differ or faulted`. Witness: a d > 0 walk, `([a-z]{2})[0-9]` at --features all,bool-ops --no-captures (r396 READY-U3-3).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5668-wv-entry-clause-dropped'
SAB_FILE='memfn/src/vany.c'
SAB_SUITES='g2wv'
SAB_DESC='the set-find kernel'"'"'s entry clause loses `C + d >= N ||`, so a d > 0 walk at search_from near n computes N - (C + d) wrapped and runs its blocks past the subject'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5668. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "([a-z]{2})[0-9]" | grep -qF -- "if (rx_mf1_c + 2 >= rx_mf1_n ||"; then echo D2-ENTRY; else echo "miss: no d2 entry"; fi'
SAB_REACH_EXPECT='D2-ENTRY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "    if (%s >= %s || %s - %s < %u) return %s(%s, %s, %s);\n", at.p, k->n, k->n,'
SAB_AFTER='    kit_out(o, "    if (%s - %s < %u) return %s(%s, %s, %s);\n", k->n,   /* SABOTAGE S5668 */'
