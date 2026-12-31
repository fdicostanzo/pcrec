#!/usr/bin/env bash
# S5667 -- R-64 U2 branch 1, kept at U2' (walk_vector.md rev 4.1 §0.7, §3.4.5, §6): the walk macro's body (U2: the walk function's `__body`) is rendered from B-walk's find where the chosen search row is B-walk-table, so the body walks the stop's compares while the table and its cursor are the chosen row's (answer-identical: both walks stop at the same byte).
# (Lane r64u2, 2026-12-28.) Detectors: tests/memfn/wrap_shape_check.py (run by tests/memfn/run_simd_floor.sh, suite simdfloor): with each pair cut and each call replaced by its body (at U2': each define line cut and each use replaced by its body), the default is no longer the deny's text at every B-walk-table site (the corpus floor and the `\w` witness); and G2's window family (suite g2win, memfn/tests/run_g2_win.sh): the B-walk-table site's table is rendered with no cursor of its own (the walk-table check). THE RED LINES (r411 CHECKS-3): simdfloor's `FAIL: [wrap-shape-byte] ... not the deny's text` and `[wrap-shape-witness] \w ... its body does not hold '_st['`; g2win's `FAIL: site N: walk table: the table without its own cursor, or the cursor without it`. Its REACH tells plant from clean (r411 CHECKS-1): the body's statement line reads the table (`_st[`) on the clean tree, not on the plant. Live wherever B-walk-table is a chosen search row; withdrawn in branch 2.
# (Lane r64u2p, 2026-12-29: the anchor does not move, `wf_fn_define` still renders the body by wf_srch_find; the REACH reads the `#define RX_MF<h>_WV(` line for `_st[` in place of `_wv__body(`'s statement line, and the shape check's red line is now `... define lines cut and uses replaced by their bodies is not the deny's text`.)
# WARNING-CLEAN PLANT (lane u2s5667, 2026-12-28; cloud run 52392577601 read ANOMALY): the body rendered from
# wf_b_walk left B-walk-table's `<H>st[256]` table with no reader (-Werror=unused-const-variable in the g2win
# arm's artifact). Same class as S676 (class tables defined and never referenced) and S4093 (primed tables
# unread): the plant drops the sole reader of an emitted static. The S676 idiom: the dropped reader is kept as a
# dead reference, here `(void)<H>st; ` ahead of the walked body at a B-walk-table site, so the table is referenced and
# the only fault is still the body walking the compares while the table and cursor are the chosen row's.
SAB_ID='S5667-walk-body-from-b-walk'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor g2win'
SAB_DESC='the walk macro body is B-walk'"'"'s find at a B-walk-table site, not the chosen search row'"'"'s text'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5667. docs/dev/lanes/r64u2_report.md carries the lane run.'
SAB_REACH='T="$("$PCREC" --features all -p rx -o - --pattern "\\w")"; if printf "%s" "$T" | grep -q "_st\[256\]" && printf "%s" "$T" | awk "/^#define RX_MF[0-9]+_WV\\(/ { print; exit }" | grep -q "_st\["; then echo WALK-TABLE-BODY; else echo "miss: the walk macro body reads no table"; fi'
SAB_REACH_EXPECT='WALK-TABLE-BODY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (wf_srch_find(rc, &t)) return -1;'
SAB_AFTER='    { kb at; int32_t d = rc->w->off[rc->w->stop_ix]; kb_init(&at, art->a); wf_at(&at, rc->C, d); if (rc->w->srch->find == wf_b_walk_table) kb_printf(&t, "(void)%s; ", rc->ST); if (wf_b_walk(rc, &t, at.p ? at.p : rc->C, d)) return -1; }   /* SABOTAGE S5667 */'
