#!/usr/bin/env bash
# S6075 -- R-69 (docs/design/memfn/walk_bound.md rev 3 §6.3; id confirmed by main, R-1 Q1): the FEARED EDIT, R-67's first form planted back: the gcc arm's limit is the WINDOW's bound again (`w->chi` in place of the stop byte's offset d) and the stop path's window-bound test `if (!(BOUND)) break; ` is cut, format and argument together (one multi-line literal over both lines of the kb_printf, r447 F6: cut in the format alone, the arguments shift and the generated C fails to compile, every suite red for the wrong reason). Answer-identical (r447 sound: 82 w > d rows, 1.0M calls), so the one detector is the shape check on OUR text: tests/memfn/wrap_shape_check.py --form walk-loop (suite simdfloor, run_simd_floor.sh), THE RED LINE `FAIL: [wrap-shape-byte] ...: RX_MF1_WL: bound folded: the gcc arm is R-67's first form ...`. Its LIMIT: it reads the text pcrec emits, never what a later gcc does with it (walk_bound.md §6.5).
# (Lane r69build, 2027-01-01.) Lane r69z1 (2027-01-02, R-1): the row admits w = d = 0 sites only, so the d = 1 witness (D1) is dropped (its text's home is ba9473e61) and the limit edit is re-anchored on the one LIM line; at w = 0 the window's bound in the limit IS the stop byte's (`S + N`), so the plant's observable half is the stop path's bound test cut, and the shape check still names the fold (at w = 0 the design's literal tests `C < N` on the stop path, the fold does not).
# Lane r69z1 (2027-01-02, R-1 (i)): REACH re-aimed, the witness only (plant and claim unchanged), at a d = w = 0 site with a REAL window test (the row admits no other since R-69 v2 landed at class z; the w > 0 witness keeps today's loop): `\b[A-Z]` (D0 and the stop path's bound, now `C < N`); the D1 line left with the d > 0 text.
SAB_ID='S6075-walk-loop-bound-folded'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the window search'"'"'s one loop folds the window'"'"'s bound back into its limit and drops the stop path'"'"'s bound test (R-67'"'"'s first form)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6075. docs/dev/lanes/r69build_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o "$REACH_TMP/a.c" --pattern "\\b[A-Z]"; then grep -q "\*rx_mf1_l = rx_mf1_s + rx_mf1_n; for" "$REACH_TMP/a.c" && echo WL-STOP-LIMIT-D0 || echo wl-no-stop-limit-d0; grep -q "rx_mf1_c = (size_t)(rx_mf1_p - rx_mf1_s); if (!(rx_mf1_c < rx_mf1_n)) break; if RX_MF1_WT(" "$REACH_TMP/a.c" && echo WL-STOP-BOUND || echo wl-no-stop-bound; fi'
SAB_REACH_EXPECT='WL-STOP-LIMIT-D0
WL-STOP-BOUND'
# REACH's miss lines are lower case (lane r67loop1's lesson): `grep -qF` reads each expect line as a SUBSTRING.
SAB_REACH_POP='tests/memfn/wrap_shape_check.py|^    \("\\\\b\[A-Z\]", \["--no-captures"\], "\(\*rx_mf1_p >= 65|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(&lim, "%s + %s", rc->S, rc->N);'
SAB_AFTER='    if (w->chi) kb_printf(&lim, "%s + (%s > %d ? %s - %d : 0)", rc->S, rc->N, w->chi, rc->N, w->chi); else kb_printf(&lim, "%s + %s", rc->S, rc->N);   /* SABOTAGE S6075 */'
SAB_FILE2='memfn/src/window_find.c'
SAB_BEFORE2='    kb_printf(&g, "%s = (size_t)(%s - %s); if (!(%s)) break; if %s(%s, %s, %s) { %s = 1; break; } } } ",
              rc->C, rc->P, rc->S, bound.p, rc->WT, rc->S, rc->N, rc->C, rc->F);'
SAB_AFTER2='    kb_printf(&g, "%s = (size_t)(%s - %s); if %s(%s, %s, %s) { %s = 1; break; } } } ",   /* SABOTAGE S6075 */
              rc->C, rc->P, rc->S, rc->WT, rc->S, rc->N, rc->C, rc->F);'
SAB_COUNT2=1
