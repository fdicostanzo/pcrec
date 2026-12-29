#!/usr/bin/env bash
# S5666 -- R-64 U2 (walk_vector.md §6, its sabotage table): the walk function's call is written without its assignment (`<H>wv(S, N, C); `), so the loop's cursor never moves to the stop the walk found: the TEST then reads a stop B never proved (window_find.c header, TEST), and candidates whose stop fails are accepted.
# (Lane r64u2, 2026-12-28.) Detectors: the corpus answers (suite harness, scoped to tests/ucp, whose `\d`/`\s`/`\w` windows are walk sites) and G2's window family (suite g2win, memfn/tests/run_g2_win.sh: its generated window sites' answers against g2/g2_win_ref.c). It compiles: the call's value is discarded, no warning at -O2. Seen broadly, not only on short windows (r411 CHECKS-4): on tests/ucp the plant moves 51 compiling blocks and answers WRONG on 49 of the 50 checkable ones against libpcre2 (the clean tree on 0). THE RED LINES (r411 CHECKS-3): the harness's per-case answer lines on tests/ucp, `tests/ucp/byte.rxt:22: expected 'nomatch' got 'match 0 1' for pattern '(*UCP)\w' ...` (r411's Mac run: 589 failed), and g2win's driver lines `FAIL: site <name> PLAN: layout ...` (g2/g2_win_run.c, the answer against g2/g2_win_ref.c; lane r64u2fix's Mac run: 850 failed, the clean tree 2).
SAB_ID='S5666-walk-call-unassigned'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2win harness'
SAB_HARNESS_TARGET='tests/ucp'
SAB_DESC='the walk function'"'"'s call is written without assigning the cursor, so the window search tests candidates at a stop it never found'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5666. docs/dev/lanes/r64u2_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - --pattern "\\d{8}" | grep -q "_c = rx_mf[0-9]*_wv("; then echo WV-CALL-ASSIGNS; else echo NO-WV-CALL; fi'
SAB_REACH_EXPECT='WV-CALL-ASSIGNS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(b, "%s = %s(%s, %s, %s); ", rc->C, rc->WV, rc->S, rc->N, rc->C);'
SAB_AFTER='    kb_printf(b, "%s(%s, %s, %s); ", rc->WV, rc->S, rc->N, rc->C);   /* SABOTAGE S5666 */'
