#!/usr/bin/env bash
# S5661 -- R-64 U3: The `MEMFN_FORMS` token not written. Nets: simd_guarded_check.py (the stamp against the counted guarded text; suite simdfloor) and C11's movers half (integration.md §18.2; suite stamps). Witness: a walk site at each of armv8-a, x86-64, x86-64-v3 (r390 F27).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5661-wv-forms-token-dropped'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor memfnstamps'
SAB_DESC='a walk site that renders its level bodies writes no MEMFN_FORMS token, so the artifact claims no SIMD form while it guards bytes'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5661. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "MEMFN_FORMS \"walk-vector@q16\""; then echo FORMS-TOKEN; else echo "miss: no forms token"; fi'
SAB_REACH_EXPECT='FORMS-TOKEN'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_note_form(&art->forms, mf_formlv[wv_rows[ix[0]]].form, lv, nr);'
SAB_AFTER='    (void)lv;   /* SABOTAGE S5661 */'
