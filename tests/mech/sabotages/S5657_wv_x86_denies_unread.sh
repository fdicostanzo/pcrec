#!/usr/bin/env bash
# S5657 -- R-64 U3: `walk-vector-w32` / `-w16` deny unread. Net: tests/axes/memfn_arm.py's DIFFER rows for the two denies at x86-64-v3 (any host: text only). THE RED LINE: memfn_arm.py's `WITNESS ... did not differ under the deny`.
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5657-wv-x86-denies-unread'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='axesmemfn'
SAB_DESC='the walk table names no deny for its x86 rows, so --memfn=no-walk-vector-w32 and -w16 still render their level bodies'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5657. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if ! o=$("$PCREC" --features all -p rx -o - -fmemfn-simd=x86-64-v3 --memfn=no-walk-vector-w32,no-walk-vector-w16 --pattern "\\d{8}"); then echo PCREC-FAILED; elif ! printf "%s\n" "$o" | grep -q "_MF[0-9]*_WV("; then echo NO-WALK-MACRO; elif printf "%s\n" "$o" | grep -q "_wv__w"; then echo DENY-IGNORED; else echo DENY-HONOURED; fi'
SAB_REACH_EXPECT='DENY-HONOURED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return mf_formlv[wv_rows[i]].opt;'
SAB_AFTER='    return wv_rows[i] == FLV_WV_Q16 ? mf_formlv[wv_rows[i]].opt : NULL;   /* SABOTAGE S5657 */'
