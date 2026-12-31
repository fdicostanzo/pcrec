#!/usr/bin/env bash
# S5669 -- R-64 U3: A WV level helper's `always_inline` dropped. Net: C9's -O0 leg (1), o0_inline_issues: the helper's symbol (`<H>wv__q16` etc.) is then DEFINED in the -O0 object. The Mac runs it for q16; w16/w32 by the amd64 toolchain (cloud mechrows). It does not test leg (2)'s generalisation, which is S5670's. THE RED LINE: `C9 ... -O0: rx_mf1_wv is always_inline, yet its family defines rx_mf1_wv__q16`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5669-wv-level-not-always-inline'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='a walk level helper loses always_inline, so at -O0 it is a defined function the matcher calls rather than code inlined into it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5669. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "static inline __attribute__((always_inline)) size_t rx_mf1_wv__q16("; then echo LEVEL-ALWAYS-INLINE; else echo "miss: no level always inline"; fi'
SAB_REACH_EXPECT='LEVEL-ALWAYS-INLINE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED by lane r64u3fix (review r424 EMIT-2): the kernel's attrs are now the text inside `__attribute__((..))`, written by the kit's one head writer kit_fn_head; same plant (no attribute), same net.
SAB_BEFORE='    const kit_kern k = { rc->WVF, "always_inline", rc->S, rc->N, rc->C, fall,'
SAB_AFTER='    const kit_kern k = { rc->WVF, "", rc->S, rc->N, rc->C, fall,   /* SABOTAGE S5669 */'
