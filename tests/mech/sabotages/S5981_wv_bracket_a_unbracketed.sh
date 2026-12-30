#!/usr/bin/env bash
# S5981 -- R-64 U3 (r424 CHECKS-2 (g)): bracket A (`<H>wv__body`, wv_body_text) is written with no bracket open and close around it, so its lines stand as SIMD-off text: the ON text minus its brackets is no longer the OFF text. Net: C18 (simdfloor: the exclusivity and guarded-bytes legs over every walk mover).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5981-wv-bracket-a-unbracketed'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk'"'"'s bracket A is written outside any bracket'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5981. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qE "^static inline __attribute__\\(\\(always_inline, unused\\)\\) size_t rx_mf1_wv__body\\("; then echo BRACKET-A; else echo NO-BRACKET-A; fi'
SAB_REACH_EXPECT='BRACKET-A'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    out->simd_open(out->u, (int)lv[0]);
    int rcode = wv_body_text(rc, body, out);
    if (!rcode) out->puts(out->u, "\n");
    out->simd_close(out->u);'
SAB_AFTER='    int rcode = wv_body_text(rc, body, out);   /* SABOTAGE S5981 */
    if (!rcode) out->puts(out->u, "\n");'
