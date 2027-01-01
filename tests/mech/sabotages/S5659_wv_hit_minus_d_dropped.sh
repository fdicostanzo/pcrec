#!/usr/bin/env bash
# S5659 -- R-64 U3: `- d` dropped from a level body's block-hit return. Net: G2-WV at d > 0 (cases compared at d > 0, floor FLOOR_DPOS): `MISMATCH ... ref=X ... on=X+d`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5659-wv-hit-minus-d-dropped'
SAB_FILE='memfn/src/vany.c'
SAB_SUITES='g2wv'
SAB_DESC='a level body'"'"'s block hit returns the stop'"'"'s position p rather than the cursor p - d, so a d > 0 walk answers d bytes late'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5659. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "([a-z]{2})[0-9]" | grep -qF -- "if (m) return i + ((size_t)__builtin_ctzll(m) >> 2) - 2;"; then echo HIT-MINUS-D; else echo "miss: no hit minus d"; fi'
SAB_REACH_EXPECT='HIT-MINUS-D'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    wf_at(&hit, base.p ? base.p : "", -k->d);       /* a block hit, as p - d */'
SAB_AFTER='    wf_at(&hit, base.p ? base.p : "", 0);   /* SABOTAGE S5659 */'
