#!/usr/bin/env bash
# S5667 -- R-64 U2 branch 1 (walk_vector.md §3.4.5, §6): the walk function's `__body` is rendered from B-walk's find where the chosen search row is B-walk-table, so the body walks the stop's compares while the table and its cursor are the chosen row's (answer-identical: both walks stop at the same byte).
# (Lane r64u2, 2026-12-28.) Detectors: tests/memfn/wrap_shape_check.py (run by tests/memfn/run_simd_floor.sh, suite simdfloor): with each pair cut and each call replaced by its body, the default is no longer the deny's text at every B-walk-table site (the corpus floor and the `\w` witness); and G2's window family (suite g2win, memfn/tests/run_g2_win.sh): the B-walk-table site's table is rendered with no cursor of its own (the walk-table check). Live wherever B-walk-table is a chosen search row; withdrawn in branch 2.
SAB_ID='S5667-walk-body-from-b-walk'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor g2win'
SAB_DESC='the walk function body is B-walk'"'"'s find at a B-walk-table site, not the chosen search row'"'"'s text'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5667. docs/dev/lanes/r64u2_report.md carries the lane run.'
SAB_REACH='T="$("$PCREC" --features all -p rx -o - --pattern "\\w")"; if printf "%s" "$T" | grep -q "_st\[256\]" && printf "%s" "$T" | grep -q "_wv__body("; then echo WALK-TABLE-WRAPPED; else echo NO-WALK-TABLE-WRAP; fi'
SAB_REACH_EXPECT='WALK-TABLE-WRAPPED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (wf_srch_find(rc, &t)) return -1;'
SAB_AFTER='    { kb at; int32_t d = rc->w->off[rc->w->stop_ix]; kb_init(&at, art->a); wf_at(&at, rc->C, d); if (wf_b_walk(rc, &t, at.p ? at.p : rc->C, d)) return -1; }   /* SABOTAGE S5667 */'
