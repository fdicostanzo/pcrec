#!/usr/bin/env bash
# S5662 -- R-64 U3: `walk-vector-q16` deny unread. Net: tests/memfn/span_pins.py's walk deny cell at armv8-a (wants 0 walk level helpers under the deny; run by C18, run_simd_floor.sh, any host). THE RED LINE: span_pins.py's `walk deny cell ...: ... level helper(s)`.
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5662-wv-q16-deny-unread'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk table names no deny for its q16 row, so --memfn=no-walk-vector-q16 still renders its level body'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5662. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if ! o=$("$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --memfn=no-walk-vector-q16 --pattern "\\d{8}"); then echo PCREC-FAILED; elif ! printf "%s\n" "$o" | grep -q "_MF[0-9]*_WV("; then echo NO-WALK-MACRO; elif printf "%s\n" "$o" | grep -q "_wv__q16"; then echo DENY-IGNORED; else echo DENY-HONOURED; fi'
SAB_REACH_EXPECT='DENY-HONOURED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return mf_formlv[wv_rows[i]].opt;'
SAB_AFTER='    return wv_rows[i] == FLV_WV_Q16 ? NULL : mf_formlv[wv_rows[i]].opt;   /* SABOTAGE S5662 */'
